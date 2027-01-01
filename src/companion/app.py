"""PySide6 entry point — transparent desktop companion overlay.

Phase 4 features implemented here:
- Frameless, translucent, always-on-top window (TD-009)
- Left-drag movement (character_view.py)
- Right-click context menu (character state, expression, hide, exit)
- Corner resize grip (bottom-right drag)
- System tray icon with show/hide/exit menu
- Windows auto-start toggle (winreg HKCU Run key, opt-in)
"""

from __future__ import annotations

import logging
import random
import sys

from companion import APP_NAME, APP_VERSION
from companion.character_view import MODEL_PATH, create_character_view
from companion.config import ConfigManager, PROJECT_ROOT
from companion.errors import install_exception_hook
from companion.modules.ai_brain import AiBrain
from companion.modules.app_awareness import AppAwareness
from companion.modules.screen_awareness import ScreenAwareness
from companion.modules.online_research import OnlineResearcher
from companion.modules.automation import AutomationManager
from companion.modules.behaviour_engine import BehaviourEngine

# ---------------------------------------------------------------------------
# Tray icon: generate a small coloured icon programmatically (no asset file
# required) so the tray works out-of-the-box on a fresh checkout.
# ---------------------------------------------------------------------------

def _make_tray_icon():
    """Return a QIcon suitable for the system tray (32×32, blue circle)."""
    from PySide6.QtGui import QBrush, QColor, QIcon, QPainter, QPixmap
    from PySide6.QtCore import Qt

    size = 32
    px = QPixmap(size, size)
    px.fill(QColor(0, 0, 0, 0))
    painter = QPainter(px)
    painter.setRenderHint(QPainter.RenderHint.Antialiasing)
    painter.setBrush(QBrush(QColor("#3a7bd5")))
    painter.setPen(QColor("#1a4a9a"))
    painter.drawEllipse(2, 2, size - 4, size - 4)
    # Draw a simple "S" letter so it's recognisable in the tray
    painter.setPen(QColor("white"))
    from PySide6.QtGui import QFont
    font = QFont("Arial", 14, QFont.Weight.Bold)
    painter.setFont(font)
    painter.drawText(px.rect(), Qt.AlignmentFlag.AlignCenter, "S")
    painter.end()
    return QIcon(px)


# ---------------------------------------------------------------------------
# Windows auto-start helpers
# ---------------------------------------------------------------------------

_RUN_KEY = r"Software\Microsoft\Windows\CurrentVersion\Run"
_APP_REG_NAME = "AIDesktopCompanion"


def _get_autostart_state() -> bool:
    """Return True if the app is currently registered to start with Windows."""
    try:
        import winreg
        key = winreg.OpenKey(winreg.HKEY_CURRENT_USER, _RUN_KEY, 0, winreg.KEY_READ)
        winreg.QueryValueEx(key, _APP_REG_NAME)
        winreg.CloseKey(key)
        return True
    except (OSError, FileNotFoundError):
        return False


def _set_autostart(enabled: bool, logger: logging.Logger) -> None:
    """Add or remove the app from the Windows HKCU Run registry key."""
    try:
        import winreg
        key = winreg.OpenKey(
            winreg.HKEY_CURRENT_USER, _RUN_KEY, 0,
            winreg.KEY_SET_VALUE | winreg.KEY_QUERY_VALUE,
        )
        if enabled:
            # Prefer pythonw.exe so auto-start does not open a console window
            pythonw_exe = PROJECT_ROOT / ".venv" / "Scripts" / "pythonw.exe"
            python_exe = str(pythonw_exe if pythonw_exe.is_file() else PROJECT_ROOT / ".venv" / "Scripts" / "python.exe")
            main_script = str(PROJECT_ROOT / "main.py")
            value = f'"{python_exe}" "{main_script}"'
            winreg.SetValueEx(key, _APP_REG_NAME, 0, winreg.REG_SZ, value)
            logger.info("Auto-start registered: %s", value)
        else:
            try:
                winreg.DeleteValue(key, _APP_REG_NAME)
                logger.info("Auto-start removed from registry.")
            except FileNotFoundError:
                pass  # Already absent — that's fine
        winreg.CloseKey(key)
    except OSError as exc:
        logger.warning("Failed to update auto-start registry key: %s", exc)


# ---------------------------------------------------------------------------
# Listening chime — short two-tone "I am listening" sound (Windows)
# ---------------------------------------------------------------------------

_last_chime = [0.0]
_LISTEN_START_TONES = ((880.0, 0.07), (1175.0, 0.10))
_LISTEN_END_TONES = ((1175.0, 0.06), (660.0, 0.11))


def _write_chime_wav(path: str, tones: tuple[tuple[float, float], ...]) -> None:
    import math
    import os
    import struct
    import wave

    if os.path.isfile(path):
        return
    rate = 22050
    frames = bytearray()
    for frequency, duration in tones:
        count = int(rate * duration)
        for index in range(count):
            envelope = min(1.0, index / 180.0) * (1.0 - index / count)
            sample = int(
                11000 * envelope * math.sin(2 * math.pi * frequency * index / rate)
            )
            frames += struct.pack("<h", sample)
    with wave.open(path, "wb") as wav:
        wav.setnchannels(1)
        wav.setsampwidth(2)
        wav.setframerate(rate)
        wav.writeframes(bytes(frames))


def _play_chime(filename: str, tones: tuple[tuple[float, float], ...]) -> None:
    import os
    import tempfile

    try:
        import winsound

        path = os.path.join(tempfile.gettempdir(), filename)
        _write_chime_wav(path, tones)
        winsound.PlaySound(path, winsound.SND_FILENAME | winsound.SND_ASYNC)
    except (ImportError, OSError, RuntimeError) as exc:
        logging.getLogger("companion").warning(
            "Could not play audio cue %s: %s", filename, exc
        )
        from PySide6.QtWidgets import QApplication
        QApplication.beep()


def _play_listen_chime() -> None:
    """Play the rising cue when the companion starts listening."""
    import time

    now = time.time()
    if now - _last_chime[0] < 0.8:
        return
    _last_chime[0] = now
    _play_chime("beats_listen_start.wav", _LISTEN_START_TONES)


def _play_listen_end_chime() -> None:
    """Play a distinct falling cue when microphone capture ends."""
    _play_chime("beats_listen_end.wav", _LISTEN_END_TONES)


def _configure_overlay_size(
    window, width: int, height: int, character_view=None
) -> None:
    window.resize(max(90, min(int(width), 200)), max(110, min(int(height), 240)))
    window.setMinimumSize(90, 110)
    if character_view is not None:
        character_view.setMinimumSize(90, 110)


class _Wander:
    """Drift Beats horizontally while keeping it anchored above the taskbar."""

    def __init__(self) -> None:
        self.x = 0.0
        self.y = 0.0
        self.tx = 0.0
        self.ty = 0.0
        self.moving = False
        self.pause = 2.0
        self.speed = 60.0

    def _bottom_y(self, win) -> float:
        screen = win.screen()
        geometry = screen.availableGeometry() if screen is not None else win.geometry()
        return float(geometry.bottom() - win.height() - 8)

    def pick_target(self, win) -> None:
        screen = win.screen()
        geometry = screen.availableGeometry() if screen is not None else win.geometry()
        left = geometry.left() + 20
        right = geometry.right() - win.width() - 20
        if right <= left:
            right = left + 1
        self.tx = float(random.randint(left, right))
        self.ty = self._bottom_y(win)

    def tick(self, win, root, *, dragging: bool, active: bool) -> None:
        if root is None or not win.isVisible():
            return
        if dragging:
            if self.moving:
                self.moving = False
                root.setProperty("animationState", "idle")
            return

        bottom_y = self._bottom_y(win)
        if abs(win.y() - bottom_y) > 1:
            win.move(win.x(), int(bottom_y))

        if active:
            if self.moving:
                self.moving = False
                root.setProperty("animationState", "idle")
            return

        if not self.moving:
            self.pause -= 0.033
            if self.pause <= 0.0:
                self.x = float(win.x())
                self.y = float(win.y())
                self.pick_target(win)
                if abs(self.tx - self.x) < 8:
                    self.pause = random.uniform(3.0, 6.0)
                    return
                self.moving = True
            return

        dx = self.tx - self.x
        distance = abs(dx)
        step = self.speed * 0.033
        if distance <= max(step, 2.0):
            win.move(int(round(self.tx)), int(round(self.ty)))
            self.moving = False
            self.pause = random.uniform(3.0, 7.0)
            return
        self.x += (dx / distance) * step
        win.move(int(round(self.x)), int(round(self.ty)))


# ---------------------------------------------------------------------------
# Main GUI entry point
# ---------------------------------------------------------------------------

def run_gui(
    config: ConfigManager,
    logger: logging.Logger,
    *,
    auto_close_ms: int | None = None,
) -> int:
    """Launch the transparent, always-on-top desktop companion window."""
    try:
        from PySide6.QtCore import Qt, QTimer
        from PySide6.QtGui import QAction, QCloseEvent
        from PySide6.QtWidgets import (
            QApplication,
            QMainWindow,
            QMenu,
            QMessageBox,
            QSizeGrip,
            QSystemTrayIcon,
            QVBoxLayout,
            QWidget,
        )
        from PySide6.QtGui import QColor
    except ImportError as exc:
        logger.error(
            "PySide6 is not installed or failed to import: %s. "
            "Install dependencies in .venv before launching the GUI.",
            exc,
        )
        return 1

    app = QApplication.instance()
    if app is None:
        app = QApplication(sys.argv)
    # Prevent the app from quitting when the overlay is hidden to tray
    app.setQuitOnLastWindowClosed(False)
    app.setApplicationName(str(config.get("app.name", APP_NAME)))
    app.setApplicationVersion(str(config.get("app.version", APP_VERSION)))

    tray_icon = _make_tray_icon()

    class CompanionOverlay(QMainWindow):
        def __init__(self) -> None:
            super().__init__()
            self.setWindowTitle(f"{config.get('app.name', APP_NAME)} — Desktop Companion")
            self.setWindowFlags(
                Qt.WindowType.FramelessWindowHint
                | Qt.WindowType.WindowStaysOnTopHint
                | Qt.WindowType.Tool        # keeps it off the taskbar
            )
            self.setAttribute(Qt.WidgetAttribute.WA_TranslucentBackground, True)
            self.setAttribute(Qt.WidgetAttribute.WA_DeleteOnClose, False)
            self.setStyleSheet("QMainWindow { background: transparent; }")
            # Small size for Beats — 110×130 px default
            _configure_overlay_size(
                self, config.get("window.width", 110), config.get("window.height", 130)
            )

            # Position: bottom-centre by default; restore saved pos if available
            saved_x = config.get("window.x")
            saved_y = config.get("window.y")
            if (
                config.get("window.remember_position", True)
                and saved_x is not None
                and saved_y is not None
            ):
                self.move(int(saved_x), int(saved_y))
            else:
                # Place at bottom-centre on first run
                from PySide6.QtWidgets import QApplication as _QApp
                scr = _QApp.primaryScreen()
                if scr is not None:
                    geo = scr.availableGeometry()
                    self.move(
                        geo.center().x() - self.width() // 2,
                        geo.bottom() - self.height() - 8,
                    )

            # --- Central widget & layout ---------------------------------
            central = QWidget()
            central.setAttribute(Qt.WidgetAttribute.WA_TranslucentBackground, True)
            central.setStyleSheet("background: transparent;")
            layout = QVBoxLayout(central)
            layout.setContentsMargins(0, 0, 0, 0)
            layout.setSpacing(0)

            self.character_view = create_character_view()
            _configure_overlay_size(
                self,
                config.get("window.width", 110),
                config.get("window.height", 130),
                self.character_view,
            )
            self.character_view.setAttribute(Qt.WidgetAttribute.WA_TranslucentBackground, True)
            self.character_view.setClearColor(QColor(0, 0, 0, 0))
            layout.addWidget(self.character_view)

            # --- Corner resize grip (bottom-right) -----------------------
            self._grip = QSizeGrip(self)
            self._grip.setFixedSize(18, 18)
            self._grip.setStyleSheet(
                "QSizeGrip { background: rgba(255,255,255,40); border-radius: 4px; }"
            )
            self._grip.raise_()

            self.setCentralWidget(central)

            if not MODEL_PATH.is_file():
                logger.warning("3D character model is missing: %s", MODEL_PATH)
            self.character_view.statusChanged.connect(
                lambda: logger.info(
                "Character view status: %s", self.character_view.status().name
                )
            )
            self.character_view.setContextMenuPolicy(
                Qt.ContextMenuPolicy.CustomContextMenu
            )
            self.character_view.customContextMenuRequested.connect(
                self._show_context_menu
            )

        # ------------------------------------------------------------------
        # Resize grip repositioning
        # ------------------------------------------------------------------
        def resizeEvent(self, event) -> None:  # type: ignore[override]
            super().resizeEvent(event)
            self._grip.move(
                self.width() - self._grip.width(),
                self.height() - self._grip.height(),
            )

        # ------------------------------------------------------------------
        # Context menu
        # ------------------------------------------------------------------
        def _show_context_menu(self, position) -> None:
            root = self.character_view.rootObject()
            menu = QMenu(self)

            if root is not None:
                # Character state submenu
                state_menu = menu.addMenu("Character state")
                for state in ["Idle", "Walking", "Listening", "Talking"]:
                    action = QAction(state, state_menu)
                    action.triggered.connect(
                        lambda _checked=False, v=state: root.setProperty(
                            "animationState", v.lower()
                        )
                    )
                    state_menu.addAction(action)

                # Facial expression submenu
                expression_menu = menu.addMenu("Facial expression")
                for expression in ["Neutral", "Happy", "Concerned", "Curious"]:
                    action = QAction(expression, expression_menu)
                    action.triggered.connect(
                        lambda _checked=False, v=expression: root.setProperty(
                            "expressionState", v.lower()
                        )
                    )
                    expression_menu.addAction(action)

                menu.addSeparator()

            # Always-on-top toggle
            aot_action = QAction("Always on top", menu)
            aot_action.setCheckable(True)
            is_top = bool(
                self.windowFlags() & Qt.WindowType.WindowStaysOnTopHint
            )
            aot_action.setChecked(is_top)
            aot_action.triggered.connect(self._toggle_always_on_top)
            menu.addAction(aot_action)

            # Auto-start toggle (skipped in smoke-test mode)
            if auto_close_ms is None:
                autostart_action = QAction("Start with Windows", menu)
                autostart_action.setCheckable(True)
                autostart_action.setChecked(_get_autostart_state())
                autostart_action.triggered.connect(self._toggle_autostart)
                menu.addAction(autostart_action)

            menu.addSeparator()

            # Hide / show
            menu.addAction("Hide companion", self._hide_to_tray)
            menu.addSeparator()
            menu.addAction("Exit companion", self._quit_app)

            menu.exec(self.character_view.mapToGlobal(position))

        # ------------------------------------------------------------------
        # Always-on-top toggle
        # ------------------------------------------------------------------
        def _toggle_always_on_top(self, checked: bool) -> None:
            flags = self.windowFlags()
            if checked:
                flags |= Qt.WindowType.WindowStaysOnTopHint
            else:
                flags &= ~Qt.WindowType.WindowStaysOnTopHint
            # Re-apply flags — requires a brief hide/show to take effect
            self.setWindowFlags(flags)
            self.show()
            config.set("character.always_on_top", checked)
            logger.info("Always-on-top set to %s", checked)

        # ------------------------------------------------------------------
        # Auto-start toggle
        # ------------------------------------------------------------------
        def _toggle_autostart(self, checked: bool) -> None:
            _set_autostart(checked, logger)
            config.set("app.auto_start_with_windows", checked)

        # ------------------------------------------------------------------
        # Hide to tray
        # ------------------------------------------------------------------
        def _hide_to_tray(self) -> None:
            self.hide()
            if self._tray is not None:
                self._tray.showMessage(
                    APP_NAME,
                    "Companion is hidden. Click the tray icon to show it again.",
                    QSystemTrayIcon.MessageIcon.Information,
                    2500,
                )
            logger.info("Companion hidden to system tray.")

        # ------------------------------------------------------------------
        # Quit the whole application
        # ------------------------------------------------------------------
        def _quit_app(self) -> None:
            self._save_state()
            if self._tray is not None:
                self._tray.hide()
            QApplication.quit()

        # ------------------------------------------------------------------
        # Save window position/size to config
        # ------------------------------------------------------------------
        def _save_state(self) -> None:
            if auto_close_ms is not None:
                return
            if config.get("window.remember_position", True):
                pos = self.pos()
                config.set("window.x", pos.x())
                config.set("window.y", pos.y())
            config.set("window.width", self.width())
            config.set("window.height", self.height())
            try:
                config.save()
                logger.info("Configuration saved to %s", config.user_path)
            except OSError as exc:
                logger.warning("Failed to save configuration on close: %s", exc)

        # ------------------------------------------------------------------
        # closeEvent — clicking X (shouldn't appear on frameless window, but
        # guard it anyway) sends to tray rather than quitting outright
        # ------------------------------------------------------------------
        def closeEvent(self, event: QCloseEvent) -> None:
            if auto_close_ms is not None:
                # Smoke-test: really close
                logger.info("Smoke-test mode: closing window.")
                event.accept()
                return
            # Normal operation: intercept close → hide to tray
            event.ignore()
            self._hide_to_tray()

        # Tray reference set by the outer scope after construction
        _tray: "QSystemTrayIcon | None" = None

    # -----------------------------------------------------------------------
    # Build and show the overlay
    # -----------------------------------------------------------------------
    window = CompanionOverlay()

    # -----------------------------------------------------------------------
    # System tray
    # -----------------------------------------------------------------------
    tray = QSystemTrayIcon(tray_icon, app)
    tray.setToolTip(APP_NAME)
    window._tray = tray  # type: ignore[attr-defined]

    tray_menu = QMenu()

    show_action = QAction("Show companion", tray_menu)
    show_action.triggered.connect(lambda: (window.show(), window.raise_(), window.activateWindow()))
    tray_menu.addAction(show_action)

    hide_action = QAction("Hide companion", tray_menu)
    hide_action.triggered.connect(window._hide_to_tray)
    tray_menu.addAction(hide_action)

    tray_menu.addSeparator()

    exit_action = QAction("Exit companion", tray_menu)
    exit_action.triggered.connect(window._quit_app)
    tray_menu.addAction(exit_action)

    tray.setContextMenu(tray_menu)

    # Single-click on the tray icon toggles visibility
    def _tray_activated(reason: QSystemTrayIcon.ActivationReason) -> None:
        if reason == QSystemTrayIcon.ActivationReason.Trigger:
            if window.isVisible():
                window._hide_to_tray()
            else:
                window.show()
                window.raise_()
                window.activateWindow()

    tray.activated.connect(_tray_activated)
    tray.show()

    # -----------------------------------------------------------------------
    # Exception hook with optional dialog
    # -----------------------------------------------------------------------
    def show_error_dialog(message: str, _exc: BaseException) -> None:
        if QApplication.instance() is not None and auto_close_ms is None:
            QMessageBox.critical(
                window, "Unexpected Error", f"An error occurred:\n{message}"
            )

    install_exception_hook(
        logger,
        on_error=show_error_dialog if auto_close_ms is None else None,
    )

    window.show()
    logger.info("Desktop overlay started (%dx%d).", window.width(), window.height())

    # -----------------------------------------------------------------------
    # Phase 5/6/7 — Memory + AI Brain + Voice Engine + Chat Panel
    # -----------------------------------------------------------------------
    if auto_close_ms is None:
        from companion.modules.memory_engine import MemoryEngine
        memory = MemoryEngine(config)
        memory.start()

        brain = AiBrain(config, memory=memory)
        brain.start()

        # Phase 8 — Application Awareness
        awareness = AppAwareness(config)

        def _on_app_changed(info: dict) -> None:
            """Notify brain of active app; optionally change character state."""
            brain.set_app_context(
                info.get("hint", ""),
                info.get("category", ""),
                info.get("process", ""),
                info.get("title", ""),
            )

        awareness.on_app_changed = _on_app_changed
        awareness.start()

        # Phase 9 — Screen Awareness (capture + local vision, privacy controls)
        screen = ScreenAwareness(config, app_awareness=awareness)
        screen.start()

        # Phase 10 — Online Intelligence (web search + local summarisation)
        researcher = OnlineResearcher(config)

        # Phase 11 — Computer Automation (apps, files, browser, permissions)
        automation = AutomationManager(config)

        # Phase 12 — Behaviour Engine (mood, idle, greetings, reminders)
        from PySide6.QtCore import QObject, Signal

        class _BehaviourBridge(QObject):
            state_changed = Signal(str)
            expression_changed = Signal(str)

        behaviour_bridge = _BehaviourBridge()
        ui_state = {"value": "idle"}

        def _apply_behaviour_state(state: str) -> None:
            # Behaviour engine only reports idle; walking is driven by the
            # desktop wander controller below.
            if state in ("idle", "listening", "talking") and ui_state["value"] in ("idle", "walking"):
                ui_state["value"] = state
                _set_state(state)

        def _apply_behaviour_expression(expression: str) -> None:
            root = window.character_view.rootObject()
            if root is not None:
                root.setProperty("expressionState", expression)

        behaviour_bridge.state_changed.connect(_apply_behaviour_state)
        behaviour_bridge.expression_changed.connect(_apply_behaviour_expression)

        behaviour = BehaviourEngine(config, app_awareness=awareness)
        behaviour.on_state = behaviour_bridge.state_changed.emit
        behaviour.on_expression = behaviour_bridge.expression_changed.emit

        # Feed app changes into both the brain and the behaviour engine
        _prev_on_app_changed = awareness.on_app_changed

        def _on_app_changed_with_behaviour(info: dict) -> None:
            if _prev_on_app_changed:
                _prev_on_app_changed(info)
            behaviour.on_app_changed(info)

        awareness.on_app_changed = _on_app_changed_with_behaviour

        from companion.modules.voice_engine import VoiceEngine
        voice = VoiceEngine(config)
        voice.start()

        # Clean shutdown for memory + voice
        def _on_about_to_quit() -> None:
            behaviour.stop()
            automation.reminders.stop()
            voice.stop()
            screen.stop()
            awareness.stop()
            memory.stop()
            brain.stop()
        app.aboutToQuit.connect(_on_about_to_quit)

        # Start wake-word detection after a short delay so models can load
        def _start_wakeword() -> None:
            import time
            time.sleep(5)
            voice.start_wake_word_detection()

        import threading
        threading.Thread(target=_start_wakeword, daemon=True, name="ww-delay").start()

        from companion.chat_panel import ChatPanel
        chat = ChatPanel(
            brain, voice=voice, screen=screen, researcher=researcher,
            automation=automation,
        )

        # Reminders appear in chat
        automation.reminders.on_remind = chat.show_notice

        # Behaviour messages appear in chat; user activity wakes the companion
        behaviour.on_message = chat.show_notice
        chat.on_user_activity = behaviour.notify_interaction
        behaviour.start()

        # Periodic screen analysis results (default OFF) feed the chat panel
        screen.on_periodic_analysis = lambda text, err: chat.show_screen_result(text, err)

        # Connect character animation state changes from chat panel
        ui_busy = {"state": "idle"}

        def _set_state(state: str) -> None:
            root = window.character_view.rootObject()
            if root is not None and state in (
                "idle", "walking", "listening", "thinking",
                "searching", "analyzing", "talking",
            ):
                root.setProperty("animationState", state)

        def _on_anim_state(state: str) -> None:
            if state in (
                "idle", "walking", "listening", "thinking",
                "searching", "analyzing", "talking",
            ):
                ui_state["value"] = state
                _set_state(state)

        chat.animation_state_changed.connect(_on_anim_state)
        chat.listening_started.connect(_play_listen_chime)
        chat.listening_ended.connect(_play_listen_end_chime)

        # Saying the wake word brings the companion back if it was hidden.
        # Do NOT steal keyboard focus if it is already visible.
        def _show_on_wake() -> None:
            if window.isMinimized():
                window.showNormal()
                window.raise_()
            elif not window.isVisible():
                window.show()
                window.raise_()
                logger.info("Companion shown by wake word.")
            else:
                window.raise_()

        chat.listening_started.connect(_show_on_wake)

        # One-time fixed greeting when the companion starts (spoken once,
        # only after TTS is ready). It never speaks on its own after this.
        def _startup_greeting() -> None:
            import time as _time
            deadline = _time.time() + 30
            while _time.time() < deadline and not voice.tts_ready:
                _time.sleep(0.3)
            if voice.tts_ready:
                _time.sleep(0.6)
                voice.speak("Hello, what can I do for you today?")

        threading.Thread(target=_startup_greeting, daemon=True, name="greet").start()

        def _open_chat() -> None:
            chat.show()
            chat.raise_()
            chat.activateWindow()

        # Single-click on Beats opens chat
        window.character_view._on_click = _open_chat

        # Wire single-click on Beats → open chat
        window.character_view._on_click = _open_chat        # Memory viewer (PRD interaction menu: View memory)
        memory_dialog = None

        def _open_memory() -> None:
            nonlocal memory_dialog
            if memory_dialog is None:
                from companion.memory_panel import MemoryDialog
                memory_dialog = MemoryDialog(memory, window)
            memory_dialog.refresh()
            memory_dialog.show()
            memory_dialog.raise_()
            memory_dialog.activateWindow()

        # Mouse gaze (PRD §11.2 look towards the mouse)
        from PySide6.QtGui import QCursor

        def _update_gaze() -> None:
            root = window.character_view.rootObject()
            if root is None:
                return
            cursor = QCursor.pos()
            center = window.frameGeometry().center()
            screen = window.screen()
            sw = screen.geometry().width() if screen is not None else 1920
            sh = screen.geometry().height() if screen is not None else 1080
            dx = max(-1.0, min(1.0, (cursor.x() - center.x()) / max(sw * 0.45, 1.0)))
            dy = max(-1.0, min(1.0, (cursor.y() - center.y()) / max(sh * 0.45, 1.0)))
            root.setProperty("lookYaw", dx * 16.0)
            root.setProperty("lookPitch", -dy * 8.0)

        gaze_timer = QTimer(window)
        gaze_timer.timeout.connect(_update_gaze)
        gaze_timer.start(120)

        # Drift horizontally along the bottom; listening/speaking only pauses
        # the drift, not the bottom-edge anchor.
        wander = _Wander()
        wander_timer = QTimer(window)
        wander_timer.timeout.connect(
            lambda: wander.tick(
                window,
                window.character_view.rootObject(),
                dragging=window.character_view.dragging,
                active=ui_state["value"] in (
                    "listening", "thinking", "searching", "analyzing", "talking"
                ),
            )
        )
        wander_timer.start(33)

        # Add "Open chat" to tray menu (insert before the separator before Exit)
        open_chat_action = QAction("Open chat", tray_menu)
        open_chat_action.triggered.connect(_open_chat)
        memory_action = QAction("View memory", tray_menu)
        memory_action.triggered.connect(_open_memory)
        # Insert at position 0 (top of tray menu)
        first_action = tray_menu.actions()[0] if tray_menu.actions() else None
        if first_action:
            tray_menu.insertAction(first_action, open_chat_action)
            tray_menu.insertAction(first_action, memory_action)
        else:
            tray_menu.addAction(open_chat_action)
            tray_menu.addAction(memory_action)

        # Patch context menu to include "Open chat" — override method on window
        _original_context_menu = window._show_context_menu

        def _patched_context_menu(position) -> None:
            root = window.character_view.rootObject()
            menu = QMenu(window)
            # Open chat at top
            menu.addAction("Open chat", _open_chat)
            menu.addAction("View memory", _open_memory)

            # Phase 9 — Screen awareness menu items
            def _analyse_screen_from_menu() -> None:
                _open_chat()
                chat.analyse_screen()

            menu.addAction("Analyse screen", _analyse_screen_from_menu)

            def _search_online_from_menu() -> None:
                from PySide6.QtWidgets import QInputDialog
                query, ok = QInputDialog.getText(
                    window, "Search the internet", "What should I search for?"
                )
                if ok and query.strip():
                    _open_chat()
                    chat._add_bubble(query.strip(), "user")
                    chat.search_online(query.strip())

            menu.addAction("Search the internet", _search_online_from_menu)

            def _open_app_from_menu() -> None:
                from PySide6.QtWidgets import QInputDialog
                name, ok = QInputDialog.getText(
                    window, "Open application", "Application name or path:"
                )
                if ok and name.strip():
                    _open_chat()
                    chat.submit_text(f"open {name.strip()}")

            menu.addAction("Open application", _open_app_from_menu)

            def _search_files_from_menu() -> None:
                from PySide6.QtWidgets import QInputDialog
                query, ok = QInputDialog.getText(
                    window, "Search files", "File name contains:"
                )
                if ok and query.strip():
                    _open_chat()
                    chat.submit_text(f"search files for {query.strip()}")

            menu.addAction("Search files", _search_files_from_menu)

            screen_toggle = QAction("Screen awareness", menu)
            screen_toggle.setCheckable(True)
            screen_toggle.setChecked(screen.enabled)
            screen_toggle.triggered.connect(screen.set_enabled)
            menu.addAction(screen_toggle)

            pause_toggle = QAction("Pause screen awareness", menu)
            pause_toggle.setCheckable(True)
            pause_toggle.setChecked(screen.paused)
            pause_toggle.triggered.connect(screen.set_paused)
            menu.addAction(pause_toggle)

            menu.addSeparator()
            if root is not None:
                state_menu = menu.addMenu("Character state")
                for state in ["Idle", "Walking", "Listening", "Talking"]:
                    action = QAction(state, state_menu)
                    action.triggered.connect(
                        lambda _checked=False, v=state: root.setProperty(
                            "animationState", v.lower()
                        )
                    )
                    state_menu.addAction(action)

                expression_menu = menu.addMenu("Facial expression")
                for expression in ["Neutral", "Happy", "Concerned", "Curious"]:
                    action = QAction(expression, expression_menu)
                    action.triggered.connect(
                        lambda _checked=False, v=expression: root.setProperty(
                            "expressionState", v.lower()
                        )
                    )
                    expression_menu.addAction(action)

                menu.addSeparator()

            aot_action = QAction("Always on top", menu)
            aot_action.setCheckable(True)
            aot_action.setChecked(
                bool(window.windowFlags() & Qt.WindowType.WindowStaysOnTopHint)
            )
            aot_action.triggered.connect(window._toggle_always_on_top)
            menu.addAction(aot_action)

            autostart_action = QAction("Start with Windows", menu)
            autostart_action.setCheckable(True)
            autostart_action.setChecked(_get_autostart_state())
            autostart_action.triggered.connect(window._toggle_autostart)
            menu.addAction(autostart_action)

            menu.addSeparator()
            menu.addAction("Hide companion", window._hide_to_tray)
            menu.addSeparator()
            menu.addAction("Exit companion", window._quit_app)

            menu.exec(window.character_view.mapToGlobal(position))

        window.character_view.customContextMenuRequested.disconnect()
        window.character_view.customContextMenuRequested.connect(_patched_context_menu)

    if auto_close_ms is not None:
        logger.info("Smoke-test timer armed: closing in %d ms.", auto_close_ms)
        QTimer.singleShot(auto_close_ms, window.close)

    return int(app.exec())
