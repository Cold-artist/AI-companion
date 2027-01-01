"""Beats character view — animated SVG octopus with headphones.

Renders the Beats character using QPainter + QSvgRenderer so it works
perfectly inside a transparent frameless QMainWindow on Windows with no
GPU compositor conflicts (the WebEngine approach caused GPU context errors).

All animations run via QPropertyAnimation / QTimer in Python:
  - Float up/down 8 px, 3 s loop
  - Tentacle sway per leg (5 legs, alternating phase)
  - Blink every 4-6 s (eye scale Y)
  - Tilt toward drag direction, squish on drop
  - Listening / thinking / searching status aura and badge
  - Talking mouth open/close

Public interface is identical to the old QQuickWidget version so app.py
needs zero changes:
    view = create_character_view()
    view.rootObject().setProperty("animationState", "idle")
    view.rootObject().setProperty("expressionState", "happy")
    view.statusChanged        — signal, emits once after first paint
    view.setClearColor(...)   — no-op (transparency via window flags)
    view.dragging             — bool
"""

from __future__ import annotations

import math
import random
from pathlib import Path
from typing import Any

from PySide6.QtCore import (
    Property, QByteArray, QEasingCurve, QPoint, QPropertyAnimation,
    QSequentialAnimationGroup, QPauseAnimation, QTimer, Qt, Signal,
    QObject, QRect, QRectF, QSizeF,
)
from PySide6.QtGui import (
    QColor, QFont, QFontMetricsF, QMouseEvent, QPainter, QPainterPath,
    QBrush, QPen, QRadialGradient, QTransform,
)
from PySide6.QtSvg import QSvgRenderer
from PySide6.QtWidgets import QWidget, QSizePolicy, QApplication

import logging
logger = logging.getLogger("companion.character_view")

# ── Compat paths (app.py references these) ───────────────────────────────────
MODEL_PATH = Path(__file__).resolve().parents[2] / "assets" / "character" / "shubh_companion.glb"
SCENE_PATH = Path(__file__).resolve().parent / "ui" / "character_scene.qml"
BEATS_SVG  = Path(__file__).resolve().parents[2] / "assets" / "character" / "beats" / "beats.svg"

# ── Beats colour palette ─────────────────────────────────────────────────────
C_BODY       = QColor("#FFB37A")
C_PHONES     = QColor("#4A4E69")
C_DARK       = QColor("#2B2140")
C_CHEEK      = QColor("#F28B6B")
C_WHITE      = QColor("#FFFFFF")
AURA_COLORS = {
    "listening": QColor("#35D8FF"),
    "thinking": QColor("#B58BFA"),
    "searching": QColor("#42DDB8"),
    "analyzing": QColor("#FFC857"),
}
STATUS_LABELS = {
    "listening": "Listening",
    "thinking": "Thinking",
    "searching": "Searching",
    "analyzing": "Checking screen",
}


# ---------------------------------------------------------------------------
# Root proxy — setProperty() called by app.py wiring
# ---------------------------------------------------------------------------

class _RootProxy:
    def __init__(self, view: "BeatsCharacterView") -> None:
        self._v = view

    def setProperty(self, name: str, value: Any) -> None:  # noqa: N802
        v = self._v
        if name == "animationState":
            v.set_anim_state(str(value))
        elif name == "expressionState":
            v.set_expr_state(str(value))
        elif name in ("lookYaw", "lookPitch"):
            # Subtle gaze: store and repaint
            if name == "lookYaw":
                v._gaze_x = float(value) / 16.0   # normalise to -1..1
            else:
                v._gaze_y = float(value) / 8.0
            v.update()
        elif name == "walkYaw":
            pass   # walking tilt handled by drag logic


# ---------------------------------------------------------------------------
# BeatsCharacterView
# ---------------------------------------------------------------------------

class BeatsCharacterView(QWidget):
    """Transparent widget that draws and animates Beats in pure Qt."""

    statusChanged = Signal()

    # Animatable float properties for QPropertyAnimation
    def _get_float_y(self): return self.__float_y
    def _set_float_y(self, v):
        self.__float_y = v
        self.update()
    _float_y_prop = Property(float, _get_float_y, _set_float_y)
    __float_y: float = 0.0

    def _get_blink(self): return self.__blink
    def _set_blink(self, v):
        self.__blink = v
        self.update()
    _blink_prop = Property(float, _get_blink, _set_blink)
    __blink: float = 1.0   # 1.0 = open, 0.06 = closed

    def _get_tilt(self): return self.__tilt
    def _set_tilt(self, v):
        self.__tilt = v
        self.update()
    _tilt_prop = Property(float, _get_tilt, _set_tilt)
    __tilt: float = 0.0   # degrees

    def _get_squish(self): return self.__squish
    def _set_squish(self, v):
        self.__squish = v
        self.update()
    _squish_prop = Property(float, _get_squish, _set_squish)
    __squish: float = 1.0   # Y scale factor

    def _get_mouth_open(self): return self.__mouth_open
    def _set_mouth_open(self, v):
        self.__mouth_open = v
        self.update()
    _mouth_open_prop = Property(float, _get_mouth_open, _set_mouth_open)
    __mouth_open: float = 0.0   # 0=smile, 1=open

    def _get_aura(self): return self.__aura
    def _set_aura(self, v):
        self.__aura = v
        self.update()
    _aura_prop = Property(float, _get_aura, _set_aura)
    __aura: float = 0.0   # 0=invisible, 1=full

    def __init__(self) -> None:
        super().__init__()
        self.setAttribute(Qt.WidgetAttribute.WA_TranslucentBackground, True)
        self.setAttribute(Qt.WidgetAttribute.WA_NoSystemBackground, True)
        self.setStyleSheet("background: transparent;")
        self.setSizePolicy(QSizePolicy.Policy.Expanding, QSizePolicy.Policy.Expanding)

        self.dragging: bool = False
        self._drag_offset: QPoint | None = None
        self._gaze_x: float = 0.0
        self._gaze_y: float = 0.0
        self._anim_state: str = "idle"
        self._expr_state: str = "neutral"
        self.__aura_color = QColor(AURA_COLORS["listening"])
        self._root_proxy = _RootProxy(self)

        # Per-leg sway phases (radians) and individual timers
        self._leg_angles = [0.0] * 5
        self._leg_phases = [i * 0.52 for i in range(5)]  # stagger
        self._leg_speeds = [2.4, 2.6, 2.5, 2.7, 2.3]    # seconds per cycle

        # Elapsed time for sway calculation
        self._t = 0.0

        # Set up animations
        self._setup_float_anim()
        self._setup_blink_anim()

        # Sway + repaint timer (33 ms ≈ 30 fps)
        self._tick_timer = QTimer(self)
        self._tick_timer.timeout.connect(self._tick)
        self._tick_timer.start(33)

        # Talking mouth toggle
        self._talk_timer = QTimer(self)
        self._talk_timer.timeout.connect(self._toggle_mouth)
        self._talk_open = False

        # Activity aura grows and fades smoothly rather than jumping each loop.
        self._aura_expand = QPropertyAnimation(self, b"_aura_prop")
        self._aura_expand.setStartValue(0.12)
        self._aura_expand.setEndValue(0.82)
        self._aura_expand.setEasingCurve(QEasingCurve.Type.InOutSine)
        self._aura_contract = QPropertyAnimation(self, b"_aura_prop")
        self._aura_contract.setStartValue(0.82)
        self._aura_contract.setEndValue(0.12)
        self._aura_contract.setEasingCurve(QEasingCurve.Type.InOutSine)
        self._aura_anim = QSequentialAnimationGroup(self)
        self._aura_anim.addAnimation(self._aura_expand)
        self._aura_anim.addAnimation(self._aura_contract)
        self._aura_anim.setLoopCount(-1)

        # Emit statusChanged once on first paint
        self._status_emitted = False

        # Set context menu policy so right-clicks propagate
        self.setContextMenuPolicy(Qt.ContextMenuPolicy.CustomContextMenu)

        # Click callback (set by app.py for open-chat on single click)
        self._on_click = None

        logger.info("BeatsCharacterView initialised.")

    # ------------------------------------------------------------------
    # Float animation — clean ping-pong using sequential group
    # ------------------------------------------------------------------
    def _setup_float_anim(self) -> None:
        down = QPropertyAnimation(self, b"_float_y_prop", self)
        down.setDuration(1500)
        down.setStartValue(0.0)
        down.setEndValue(-8.0)
        down.setEasingCurve(QEasingCurve.Type.InOutSine)

        up = QPropertyAnimation(self, b"_float_y_prop", self)
        up.setDuration(1500)
        up.setStartValue(-8.0)
        up.setEndValue(0.0)
        up.setEasingCurve(QEasingCurve.Type.InOutSine)

        self._float_group = QSequentialAnimationGroup(self)
        self._float_group.addAnimation(down)
        self._float_group.addAnimation(up)
        self._float_group.setLoopCount(-1)   # infinite loop on the group
        self._float_group.start()

    # ------------------------------------------------------------------
    # Blink animation (random interval 4–6 s)
    # ------------------------------------------------------------------
    def _setup_blink_anim(self) -> None:
        self._blink_timer = QTimer(self)
        self._blink_timer.setSingleShot(True)
        self._blink_timer.timeout.connect(self._do_blink)
        self._schedule_next_blink()

    def _schedule_next_blink(self) -> None:
        delay = random.randint(4000, 6000)
        self._blink_timer.start(delay)

    def _do_blink(self) -> None:
        close = QPropertyAnimation(self, b"_blink_prop", self)
        close.setDuration(85)
        close.setStartValue(1.0)
        close.setEndValue(0.06)
        close.setEasingCurve(QEasingCurve.Type.InOutQuad)

        open_ = QPropertyAnimation(self, b"_blink_prop", self)
        open_.setDuration(105)
        open_.setStartValue(0.06)
        open_.setEndValue(1.0)
        open_.setEasingCurve(QEasingCurve.Type.OutQuad)

        seq = QSequentialAnimationGroup(self)
        seq.addAnimation(close)
        seq.addAnimation(open_)
        seq.finished.connect(self._schedule_next_blink)
        seq.start()

    # ------------------------------------------------------------------
    # Per-frame tick — tentacle sway
    # ------------------------------------------------------------------
    def _tick(self) -> None:
        self._t += 0.033
        for i in range(5):
            period = self._leg_speeds[i]
            self._leg_angles[i] = math.sin(
                2 * math.pi * self._t / period + self._leg_phases[i]
            ) * 12.0
        self.update()

    # ------------------------------------------------------------------
    # Talking mouth toggle
    # ------------------------------------------------------------------
    def _toggle_mouth(self) -> None:
        self._talk_open = not self._talk_open
        target = 1.0 if self._talk_open else 0.0
        anim = QPropertyAnimation(self, b"_mouth_open_prop", self)
        anim.setDuration(110)
        anim.setStartValue(self.__mouth_open)
        anim.setEndValue(target)
        anim.start()

    # ------------------------------------------------------------------
    # State setters called by _RootProxy
    # ------------------------------------------------------------------
    def set_anim_state(self, state: str) -> None:
        self._anim_state = state
        if state == "talking":
            if not self._talk_timer.isActive():
                self._talk_timer.start(220)
            self._aura_anim.stop()
            self._set_aura(0.0)
        elif state in AURA_COLORS:
            self._talk_timer.stop()
            self._set_mouth_open(0.0)
            self.__aura_color = QColor(AURA_COLORS[state])
            duration = {
                "listening": 520,
                "thinking": 850,
                "searching": 420,
                "analyzing": 650,
            }[state]
            self._aura_expand.setDuration(duration)
            self._aura_contract.setDuration(duration)
            self._aura_anim.stop()
            self._aura_anim.start()
        else:
            self._talk_timer.stop()
            self._set_mouth_open(0.0)
            self._aura_anim.stop()
            self._set_aura(0.0)
        self.update()

    def _set_aura(self, v: float) -> None:
        self.__aura = v
        self.update()

    def _set_mouth_open(self, v: float) -> None:
        self.__mouth_open = v
        self.update()

    def set_expr_state(self, expr: str) -> None:
        self._expr_state = expr
        self.update()

    # ------------------------------------------------------------------
    # Mouse events — drag window
    # ------------------------------------------------------------------
    def mousePressEvent(self, event: QMouseEvent) -> None:
        if event.button() == Qt.MouseButton.LeftButton:
            self._drag_offset = (
                event.globalPosition().toPoint()
                - self.window().frameGeometry().topLeft()
            )
            self.dragging = True
            event.accept()
        else:
            super().mousePressEvent(event)

    def mouseMoveEvent(self, event: QMouseEvent) -> None:
        if self.dragging and self._drag_offset is not None:
            new_pos = event.globalPosition().toPoint() - self._drag_offset
            # Tilt proportional to horizontal speed
            dx = new_pos.x() - self.window().x()
            tilt = max(-18.0, min(18.0, dx * 0.4))
            self._do_tilt(tilt)
            # Clamp to screen
            win = self.window()
            scr = win.screen()
            if scr:
                geo = scr.availableGeometry()
                new_pos.setX(max(geo.left(), min(new_pos.x(), geo.right()  - win.width())))
                new_pos.setY(max(geo.top(),  min(new_pos.y(), geo.bottom() - win.height())))
            win.move(new_pos)
            event.accept()
        else:
            super().mouseMoveEvent(event)

    def mouseReleaseEvent(self, event: QMouseEvent) -> None:
        if event.button() == Qt.MouseButton.LeftButton and self.dragging:
            self.dragging = False
            self._drag_offset = None
            self._do_squish()
            self._do_tilt(0.0)
            event.accept()
        else:
            super().mouseReleaseEvent(event)

    def mouseDoubleClickEvent(self, event: QMouseEvent) -> None:
        if event.button() == Qt.MouseButton.LeftButton:
            self._glide_to_default()
            event.accept()
        else:
            super().mouseDoubleClickEvent(event)

    def mousePressEvent(self, event: QMouseEvent) -> None:   # type: ignore[override]
        if event.button() == Qt.MouseButton.LeftButton:
            self._click_start = event.globalPosition().toPoint()
            self._drag_offset = (
                event.globalPosition().toPoint()
                - self.window().frameGeometry().topLeft()
            )
            self.dragging = True
            event.accept()
        else:
            super().mousePressEvent(event)

    def mouseReleaseEvent(self, event: QMouseEvent) -> None:   # type: ignore[override]
        if event.button() == Qt.MouseButton.LeftButton and self.dragging:
            self.dragging = False
            end = event.globalPosition().toPoint()
            moved = (end - self._click_start).manhattanLength() if hasattr(self, '_click_start') else 999
            self._drag_offset = None
            self._do_squish()
            self._do_tilt(0.0)
            # Single click (didn't move much) → open chat
            if moved < 8 and callable(self._on_click):
                self._on_click()
            event.accept()
        else:
            super().mouseReleaseEvent(event)

    # ------------------------------------------------------------------
    # Tilt animation
    # ------------------------------------------------------------------
    def _do_tilt(self, target_deg: float) -> None:
        anim = QPropertyAnimation(self, b"_tilt_prop", self)
        anim.setDuration(120)
        anim.setStartValue(self.__tilt)
        anim.setEndValue(target_deg)
        anim.setEasingCurve(QEasingCurve.Type.OutQuad)
        anim.start()

    # ------------------------------------------------------------------
    # Squish animation on drop
    # ------------------------------------------------------------------
    def _do_squish(self) -> None:
        s1 = QPropertyAnimation(self, b"_squish_prop", self)
        s1.setDuration(120)
        s1.setStartValue(1.0)
        s1.setEndValue(0.82)
        s1.setEasingCurve(QEasingCurve.Type.OutQuad)

        s2 = QPropertyAnimation(self, b"_squish_prop", self)
        s2.setDuration(160)
        s2.setStartValue(0.82)
        s2.setEndValue(1.06)
        s2.setEasingCurve(QEasingCurve.Type.OutBounce)

        s3 = QPropertyAnimation(self, b"_squish_prop", self)
        s3.setDuration(100)
        s3.setStartValue(1.06)
        s3.setEndValue(1.0)

        seq = QSequentialAnimationGroup(self)
        seq.addAnimation(s1)
        seq.addAnimation(s2)
        seq.addAnimation(s3)
        seq.start()

    # ------------------------------------------------------------------
    # setClearColor — no-op: transparency is handled by WA_TranslucentBackground
    # ------------------------------------------------------------------
    def setClearColor(self, color) -> None:   # noqa: N802
        pass   # transparency already set via widget attributes

    # ------------------------------------------------------------------
    # rootObject() — returns the proxy that app.py calls setProperty() on
    # ------------------------------------------------------------------
    def rootObject(self):  # noqa: N802
        return self._root_proxy

    # ------------------------------------------------------------------
    # status() — stub to match QQuickWidget.status API used in app.py
    # ------------------------------------------------------------------
    class _Status:
        name = "Ready"

    def status(self):
        return self._Status()
    def _glide_to_default(self) -> None:
        win = self.window()
        scr = win.screen()
        if scr is None:
            return
        geo = scr.availableGeometry()
        tx = geo.right()  - win.width()  - 24
        ty = geo.bottom() - win.height() - 8
        _animate_window(win, tx, ty)

    # ------------------------------------------------------------------
    # Paint — draw Beats entirely in QPainter
    # ------------------------------------------------------------------
    def paintEvent(self, event) -> None:   # type: ignore[override]
        if not self._status_emitted:
            self._status_emitted = True
            QTimer.singleShot(0, self.statusChanged.emit)

        p = QPainter(self)
        p.setRenderHint(QPainter.RenderHint.Antialiasing)
        p.setRenderHint(QPainter.RenderHint.SmoothPixmapTransform)

        w, h = self.width(), self.height()
        # Character occupies the central 90% of the widget
        size = min(w, h) * 0.90
        cx = w / 2.0
        cy = h / 2.0

        # Apply float offset + tilt + squish
        p.translate(cx, cy + self.__float_y)
        p.rotate(self.__tilt)
        p.scale(1.0, self.__squish)

        # Scale so 200-unit viewBox fills *size* pixels
        s = size / 200.0
        p.scale(s, s)
        # Shift so (0,0) is top-left of the 200×200 viewBox
        p.translate(-100.0, -100.0)

        self._draw_beats(p)
        if self._anim_state in STATUS_LABELS:
            self._draw_status_badge(p)

        p.end()

    def _draw_status_badge(self, p: QPainter) -> None:
        label = STATUS_LABELS[self._anim_state]
        font = QFont("Segoe UI")
        font.setPointSizeF(7.0)
        font.setWeight(QFont.Weight.DemiBold)
        width = QFontMetricsF(font).horizontalAdvance(label) + 22
        height = QFontMetricsF(font).height() + 4
        bounds = QRectF((self.width() - width) / 2, 2, width, height)

        p.save()
        p.resetTransform()
        p.setFont(font)
        p.setPen(QPen(self.__aura_color, 1.2))
        p.setBrush(QBrush(QColor(20, 25, 42, 235)))
        p.drawRoundedRect(bounds, height / 2, height / 2)

        dot = QColor(self.__aura_color)
        dot.setAlphaF(0.72 + 0.28 * (0.5 + 0.5 * math.sin(self._t * 4.0)))
        p.setPen(Qt.PenStyle.NoPen)
        p.setBrush(QBrush(dot))
        p.drawEllipse(QRectF(bounds.left() + 5, bounds.center().y() - 2, 4, 4))

        p.setPen(QColor("#F5F7FF"))
        text_bounds = QRectF(bounds.left() + 13, bounds.top(), width - 16, height)
        p.drawText(
            text_bounds,
            Qt.AlignmentFlag.AlignLeft | Qt.AlignmentFlag.AlignVCenter,
            label,
        )
        p.restore()

    def _draw_beats(self, p: QPainter) -> None:
        """Draw the full Beats character centred on (100,100) in viewBox coords."""
        # ── Activity aura ─────────────────────────────────────────────
        if self.__aura > 0.01:
            aura_c = QColor(self.__aura_color)
            aura_c.setAlphaF(self.__aura * 0.45)
            p.setBrush(QBrush(aura_c))
            ring = QColor(self.__aura_color)
            ring.setAlphaF(0.4 + self.__aura * 0.6)
            p.setPen(QPen(ring, 2.5))
            r = 63 + (1.0 - self.__aura) * 13
            p.drawEllipse(QRectF(100 - r, 95 - r, r * 2, r * 2))

        # ── Soft oval shadow ──────────────────────────────────────────
        shadow = QColor(0, 0, 0, 30)
        p.setBrush(QBrush(shadow))
        p.setPen(Qt.PenStyle.NoPen)
        p.drawEllipse(QRectF(62, 152, 76, 14))

        # ── Tentacles ────────────────────────────────────────────────
        # 5 tentacles: base points relative to (100,95) per the SVG
        bases = [(-36,35), (-17,45), (5,48), (23,44), (39,32)]
        ends  = [(-72,63), (-37,87), (15,91), (47,84), (75,56)]
        pen = QPen(C_BODY)
        pen.setWidth(17)
        pen.setCapStyle(Qt.PenCapStyle.RoundCap)
        p.setPen(pen)
        p.setBrush(Qt.BrushStyle.NoBrush)
        for i, ((bx, by), (ex, ey)) in enumerate(zip(bases, ends)):
            # sway: rotate each leg around its base
            ang = math.radians(self._leg_angles[i])
            # rotate end point around base
            rx = (ex - bx) * math.cos(ang) - (ey - by) * math.sin(ang) + bx
            ry = (ex - bx) * math.sin(ang) + (ey - by) * math.cos(ang) + by
            path = QPainterPath()
            path.moveTo(100 + bx, 95 + by)
            # quadratic bezier: control point halfway with a slight outward push
            cpx = 100 + (bx + rx) / 2
            cpy = 95 + (by + ry) / 2
            path.quadTo(cpx, cpy, 100 + rx, 95 + ry)
            p.drawPath(path)

        # ── Body ──────────────────────────────────────────────────────
        p.setBrush(QBrush(C_BODY))
        p.setPen(Qt.PenStyle.NoPen)
        p.drawEllipse(QRectF(40, 35, 120, 120))

        # ── Headphones band ───────────────────────────────────────────
        band_pen = QPen(C_PHONES)
        band_pen.setWidth(9)
        band_pen.setCapStyle(Qt.PenCapStyle.RoundCap)
        p.setPen(band_pen)
        p.setBrush(Qt.BrushStyle.NoBrush)
        path = QPainterPath()
        path.moveTo(40, 90)
        path.quadTo(42, 27, 100, 27)
        path.quadTo(158, 27, 160, 90)
        p.drawPath(path)

        # ── Headphone earcups ─────────────────────────────────────────
        p.setBrush(QBrush(C_PHONES))
        p.setPen(Qt.PenStyle.NoPen)
        # Left earcup
        _rounded_rect(p, 28, 75, 23, 40, 9)
        # Right earcup
        _rounded_rect(p, 149, 75, 23, 40, 9)

        # ── Eyes ──────────────────────────────────────────────────────
        # Apply expression transform
        gaze_dx = self._gaze_x * 3.0
        gaze_dy = self._gaze_y * 2.0

        # Eye whites (behind irises)
        p.setBrush(QBrush(C_DARK))
        p.setPen(Qt.PenStyle.NoPen)

        eye_sy = self.__blink   # scale Y for blink
        for (ex, ey) in [(78, 98), (122, 98)]:
            p.save()
            p.translate(ex + gaze_dx, ey + gaze_dy)
            # Expression tilt
            if self._expr_state == "curious":
                p.rotate(-8 if ex < 100 else 8)
            p.scale(1.0, eye_sy)
            p.drawEllipse(QRectF(-12.5, -12.5, 25, 25))
            p.restore()

        # Eye highlights
        p.setBrush(QBrush(C_WHITE))
        for (hx, hy) in [(82, 93), (126, 93)]:
            p.save()
            p.translate(hx + gaze_dx, hy + gaze_dy)
            p.scale(1.0, eye_sy)
            p.drawEllipse(QRectF(-4.5, -4.5, 9, 9))
            p.restore()

        # Expression: sleepy half-closed overlay
        if self._expr_state == "sleepy":
            p.setBrush(QBrush(C_BODY))
            p.setPen(Qt.PenStyle.NoPen)
            for (ex, ey) in [(78, 98), (122, 98)]:
                # Cover top half of eye
                p.drawRect(QRectF(ex - 14, ey - 14, 28, 14))

        # ── Cheeks ────────────────────────────────────────────────────
        cheek_c = QColor(C_CHEEK)
        cheek_c.setAlphaF(0.6)
        p.setBrush(QBrush(cheek_c))
        p.setPen(Qt.PenStyle.NoPen)
        p.drawEllipse(QRectF(54, 112, 18, 10))
        p.drawEllipse(QRectF(128, 112, 18, 10))

        # ── Mouth ─────────────────────────────────────────────────────
        mouth_pen = QPen(C_DARK)
        mouth_pen.setWidth(3)
        mouth_pen.setCapStyle(Qt.PenCapStyle.RoundCap)
        p.setPen(mouth_pen)
        p.setBrush(Qt.BrushStyle.NoBrush)

        path = QPainterPath()
        if self._expr_state == "happy":
            path.moveTo(90, 114)
            path.quadTo(100, 128, 110, 114)
        elif self._expr_state == "concerned":
            path.moveTo(90, 122)
            path.quadTo(100, 112, 110, 122)
        else:
            # Neutral / talking (open proportional to __mouth_open)
            cy_ctrl = 124 + self.__mouth_open * 8
            path.moveTo(93, 116)
            path.quadTo(100, cy_ctrl, 107, 116)
        p.drawPath(path)


def _rounded_rect(p: QPainter, x: float, y: float, w: float, h: float, r: float) -> None:
    """Draw a filled rounded rectangle."""
    p.drawRoundedRect(QRectF(x, y, w, h), r, r)


# ---------------------------------------------------------------------------
# Smooth window glide helper (double-click → default position)
# ---------------------------------------------------------------------------

def _animate_window(win: Any, tx: int, ty: int,
                    steps: int = 12, interval_ms: int = 25) -> None:
    sx, sy = win.x(), win.y()
    step = [0]

    def _tick() -> None:
        step[0] += 1
        t = step[0] / steps
        t2 = 1 - (1 - t) ** 3   # ease-out cubic
        win.move(int(sx + (tx - sx) * t2), int(sy + (ty - sy) * t2))
        if step[0] >= steps:
            timer.stop()

    timer = QTimer(win)
    timer.timeout.connect(_tick)
    timer.start(interval_ms)


# ---------------------------------------------------------------------------
# Public factory
# ---------------------------------------------------------------------------

def create_character_view() -> BeatsCharacterView:
    return BeatsCharacterView()


# Compat alias
DraggableCharacterView = BeatsCharacterView
