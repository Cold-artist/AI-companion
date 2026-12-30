"""Chat panel — Phase 5: lightweight text conversation UI.

A separate QWidget window (not part of the transparent overlay) that:
- Displays conversation history (user + assistant messages).
- Accepts text input and sends it to AiBrain.
- Receives responses via Qt signals (thread-safe from background thread).
- Shows model status (ready / thinking / offline).
- Provides a "Clear conversation" button.
- Opens/closes independently of the character overlay.
"""

from __future__ import annotations

import logging

from PySide6.QtCore import Qt, QMetaObject, Q_ARG, QObject, Signal, Slot
from PySide6.QtGui import QColor, QFont, QKeyEvent, QPalette
from PySide6.QtWidgets import (
    QFrame,
    QHBoxLayout,
    QLabel,
    QLineEdit,
    QPushButton,
    QScrollArea,
    QSizePolicy,
    QTextEdit,
    QVBoxLayout,
    QWidget,
)

from companion.modules.ai_brain import AiBrain

logger = logging.getLogger("companion.chat_panel")


# ---------------------------------------------------------------------------
# Signal bridge — receives AI responses from background thread safely
# ---------------------------------------------------------------------------

class _ResponseBridge(QObject):
    """Emits Qt signals from the AI background thread to the main thread."""
    response_ready = Signal(str, str)   # (text, error)
    status_changed = Signal(str)        # new status string


# ---------------------------------------------------------------------------
# Message bubble widget
# ---------------------------------------------------------------------------

class _MessageBubble(QFrame):
    """A single coloured message bubble (user or assistant)."""

    _USER_BG = "#3a7bd5"
    _USER_FG = "#ffffff"
    _ASSISTANT_BG = "#2d2d3f"
    _ASSISTANT_FG = "#e8e8f0"
    _ERROR_BG = "#6b2020"
    _ERROR_FG = "#ffcccc"

    def __init__(self, text: str, role: str, parent: QWidget | None = None) -> None:
        super().__init__(parent)
        # role: "user" | "assistant" | "error"
        if role == "user":
            bg, fg = self._USER_BG, self._USER_FG
        elif role == "error":
            bg, fg = self._ERROR_BG, self._ERROR_FG
        else:
            bg, fg = self._ASSISTANT_BG, self._ASSISTANT_FG

        self.setStyleSheet(
            f"QFrame {{ background-color: {bg}; border-radius: 10px; "
            f"padding: 8px 12px; }}"
        )
        layout = QVBoxLayout(self)
        layout.setContentsMargins(8, 6, 8, 6)

        label = QLabel(text)
        label.setWordWrap(True)
        label.setStyleSheet(f"color: {fg}; background: transparent;")
        label.setTextInteractionFlags(Qt.TextInteractionFlag.TextSelectableByMouse)
        font = QFont("Segoe UI", 10)
        label.setFont(font)
        layout.addWidget(label)
        self.setSizePolicy(QSizePolicy.Policy.Expanding, QSizePolicy.Policy.Minimum)


# ---------------------------------------------------------------------------
# SendLineEdit — sends on Enter, Shift+Enter inserts newline
# ---------------------------------------------------------------------------

class _SendLineEdit(QLineEdit):
    send_requested = Signal()

    def keyPressEvent(self, event: QKeyEvent) -> None:
        if event.key() in (Qt.Key.Key_Return, Qt.Key.Key_Enter):
            if not (event.modifiers() & Qt.KeyboardModifier.ShiftModifier):
                self.send_requested.emit()
                return
        super().keyPressEvent(event)


# ---------------------------------------------------------------------------
# ChatPanel — the main chat window
# ---------------------------------------------------------------------------

class ChatPanel(QWidget):
    """Standalone chat window driven by an AiBrain instance."""

    # Emitted when the character should switch animation state
    animation_state_changed = Signal(str)

    def __init__(self, brain: AiBrain, parent: QWidget | None = None) -> None:
        super().__init__(parent)
        self._brain = brain
        self._bridge = _ResponseBridge()
        self._bridge.response_ready.connect(self._on_response)
        self._bridge.status_changed.connect(self._on_status_changed)

        self._setup_window()
        self._build_ui()

    # ------------------------------------------------------------------
    # Window setup
    # ------------------------------------------------------------------

    def _setup_window(self) -> None:
        self.setWindowTitle("Companion — Chat")
        self.setMinimumSize(380, 520)
        self.resize(420, 580)
        self.setStyleSheet(
            "QWidget { background-color: #1a1a2e; color: #e8e8f0; }"
            "QScrollArea { border: none; }"
            "QLineEdit { background-color: #252540; color: #e8e8f0; "
            "   border: 1px solid #3a3a5c; border-radius: 6px; padding: 6px 10px; "
            "   font-size: 10pt; }"
            "QPushButton { background-color: #3a7bd5; color: white; border: none; "
            "   border-radius: 6px; padding: 6px 14px; font-size: 10pt; }"
            "QPushButton:hover { background-color: #4a8be5; }"
            "QPushButton:disabled { background-color: #2a2a4a; color: #666688; }"
            "QLabel#statusLabel { color: #8888aa; font-size: 9pt; }"
        )

    # ------------------------------------------------------------------
    # UI construction
    # ------------------------------------------------------------------

    def _build_ui(self) -> None:
        root = QVBoxLayout(self)
        root.setContentsMargins(12, 12, 12, 12)
        root.setSpacing(8)

        # --- Header bar ---
        header = QHBoxLayout()
        title = QLabel("🤖  Shubh Companion")
        title.setStyleSheet("font-size: 13pt; font-weight: bold; color: #e8e8f0;")
        header.addWidget(title)
        header.addStretch()
        self._status_label = QLabel("initialising…")
        self._status_label.setObjectName("statusLabel")
        header.addWidget(self._status_label)
        root.addLayout(header)

        # --- Divider ---
        line = QFrame()
        line.setFrameShape(QFrame.Shape.HLine)
        line.setStyleSheet("color: #3a3a5c;")
        root.addWidget(line)

        # --- Scroll area for message bubbles ---
        self._scroll = QScrollArea()
        self._scroll.setWidgetResizable(True)
        self._scroll.setHorizontalScrollBarPolicy(Qt.ScrollBarPolicy.ScrollBarAlwaysOff)
        self._scroll.setVerticalScrollBarPolicy(Qt.ScrollBarPolicy.ScrollBarAsNeeded)

        self._messages_widget = QWidget()
        self._messages_layout = QVBoxLayout(self._messages_widget)
        self._messages_layout.setAlignment(Qt.AlignmentFlag.AlignTop)
        self._messages_layout.setContentsMargins(4, 4, 4, 4)
        self._messages_layout.setSpacing(8)
        self._scroll.setWidget(self._messages_widget)
        root.addWidget(self._scroll, stretch=1)

        # --- Input row ---
        input_row = QHBoxLayout()
        self._input = _SendLineEdit()
        self._input.setPlaceholderText("Type a message… (Enter to send)")
        self._input.send_requested.connect(self._send)
        input_row.addWidget(self._input, stretch=1)

        self._send_btn = QPushButton("Send")
        self._send_btn.clicked.connect(self._send)
        input_row.addWidget(self._send_btn)
        root.addLayout(input_row)

        # --- Clear button ---
        clear_btn = QPushButton("Clear conversation")
        clear_btn.setStyleSheet(
            "QPushButton { background-color: #2a2a4a; color: #8888aa; "
            "border: 1px solid #3a3a5c; }"
            "QPushButton:hover { background-color: #3a3a5c; color: #e8e8f0; }"
        )
        clear_btn.clicked.connect(self._clear)
        root.addWidget(clear_btn)

        # Kick off status refresh
        self._refresh_status()

    # ------------------------------------------------------------------
    # Send / receive
    # ------------------------------------------------------------------

    def _send(self) -> None:
        text = self._input.text().strip()
        if not text:
            return
        self._input.clear()
        self._add_bubble(text, "user")
        self._set_ui_thinking(True)
        # Signal character to show "listening" then "talking"
        self.animation_state_changed.emit("listening")

        def _callback(response: str, error: str | None) -> None:
            # Called from background thread — hop to main thread via signal
            self._bridge.response_ready.emit(response, error or "")

        self._brain.send_message(text, callback=_callback)

    @Slot(str, str)
    def _on_response(self, text: str, error: str) -> None:
        self._set_ui_thinking(False)
        if error:
            self._add_bubble(f"⚠ {error}", "error")
            self.animation_state_changed.emit("idle")
        else:
            self._add_bubble(text, "assistant")
            self.animation_state_changed.emit("talking")

        self._refresh_status()

    @Slot(str)
    def _on_status_changed(self, status: str) -> None:
        self._update_status_label(status)

    # ------------------------------------------------------------------
    # Helpers
    # ------------------------------------------------------------------

    def _add_bubble(self, text: str, role: str) -> None:
        bubble = _MessageBubble(text, role)
        # Align user bubbles right, assistant bubbles left
        wrapper = QHBoxLayout()
        wrapper.setContentsMargins(0, 0, 0, 0)
        if role == "user":
            wrapper.addStretch()
            wrapper.addWidget(bubble)
        else:
            wrapper.addWidget(bubble)
            wrapper.addStretch()
        container = QWidget()
        container.setLayout(wrapper)
        self._messages_layout.addWidget(container)
        # Scroll to bottom
        QMetaObject.invokeMethod(
            self._scroll.verticalScrollBar(),
            "setValue",
            Qt.ConnectionType.QueuedConnection,
            Q_ARG(int, self._scroll.verticalScrollBar().maximum()),
        )

    def _set_ui_thinking(self, thinking: bool) -> None:
        self._send_btn.setEnabled(not thinking)
        self._input.setEnabled(not thinking)
        if thinking:
            self._status_label.setText("thinking…")
        else:
            self._refresh_status()

    def _refresh_status(self) -> None:
        status = self._brain.status
        model = self._brain.model_name
        if status == "ready":
            self._status_label.setText(f"model: {model}")
        elif status == "thinking":
            self._status_label.setText("thinking…")
        elif status == "offline":
            self._status_label.setText("⚠ Ollama offline")
        else:
            self._status_label.setText("initialising…")

    def _update_status_label(self, status: str) -> None:
        self._refresh_status()

    def _clear(self) -> None:
        self._brain.clear_context()
        # Remove all message bubbles from the scroll area
        while self._messages_layout.count():
            item = self._messages_layout.takeAt(0)
            if item.widget():
                item.widget().deleteLater()
        logger.info("Chat panel cleared.")

    # ------------------------------------------------------------------
    # Close — hide instead of destroy so it can be re-opened
    # ------------------------------------------------------------------

    def closeEvent(self, event) -> None:  # type: ignore[override]
        event.ignore()
        self.hide()
