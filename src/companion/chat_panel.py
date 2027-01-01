"""Chat panel — Phase 5/6: text conversation UI + voice controls.

A separate QWidget window (not part of the transparent overlay) that:
- Displays conversation history (user + assistant messages).
- Accepts text input and sends it to AiBrain.
- Receives responses via Qt signals (thread-safe from background thread).
- Shows model status (ready / thinking / offline).
- Provides a mic button for push-to-talk speech input (Phase 6).
- Speaks AI responses via TTS (Phase 6).
- Provides a "Clear conversation" button.
- Opens/closes independently of the character overlay.
"""

from __future__ import annotations

import logging

from PySide6.QtCore import Qt, QMetaObject, Q_ARG, QObject, Signal, Slot
from PySide6.QtGui import QFont, QKeyEvent
from PySide6.QtWidgets import (
    QFrame,
    QHBoxLayout,
    QLabel,
    QLineEdit,
    QPushButton,
    QScrollArea,
    QSizePolicy,
    QVBoxLayout,
    QWidget,
)

from companion.modules.ai_brain import AiBrain

logger = logging.getLogger("companion.chat_panel")


# ---------------------------------------------------------------------------
# Signal bridge — receives AI responses and voice events from background threads
# ---------------------------------------------------------------------------

class _ResponseBridge(QObject):
    """Emits Qt signals from background threads to the main thread."""
    response_ready = Signal(str, str)       # (text, error)
    status_changed = Signal(str)            # new status string
    transcript_ready = Signal(str)          # STT transcript
    tts_started = Signal()
    tts_ended = Signal()
    voice_error = Signal(str)
    listening_started = Signal()
    listening_ended = Signal()
    screen_ready = Signal(str, str)        # (answer, error)
    online_ready = Signal(str, str)        # (answer_with_sources, error)
    notice = Signal(str)                  # silent notice bubble (no speech)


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
    # Emitted when the mic opens for listening (use for chime / aura hooks)
    listening_started = Signal()
    listening_ended = Signal()

    def __init__(
        self,
        brain: AiBrain,
        voice=None,
        screen=None,
        researcher=None,
        automation=None,
        parent: QWidget | None = None,
    ) -> None:
        super().__init__(parent)
        self._brain = brain
        self._voice = voice         # VoiceEngine | None
        self._screen = screen       # ScreenAwareness | None
        self._researcher = researcher  # OnlineResearcher | None
        self._automation = automation  # AutomationManager | None
        self._tts_enabled = True    # user toggle
        self._allow_followup_after_response = False
        # Optional callback fired when the user interacts (Phase 12 behaviour)
        self.on_user_activity = None
        self._bridge = _ResponseBridge()
        self._bridge.response_ready.connect(self._on_response)
        self._bridge.status_changed.connect(self._on_status_changed)
        self._bridge.transcript_ready.connect(self._on_transcript)
        self._bridge.tts_started.connect(self._on_tts_started)
        self._bridge.tts_ended.connect(self._on_tts_ended)
        self._bridge.voice_error.connect(self._on_voice_error)
        self._bridge.listening_started.connect(self._on_listening_started)
        self._bridge.listening_ended.connect(self._on_listening_ended)
        self._bridge.screen_ready.connect(self._on_screen_result)
        self._bridge.online_ready.connect(self._on_online_result)
        self._bridge.notice.connect(self._on_notice)
        self._thinking = False
        self._listening_active = False

        # Wire voice engine callbacks → bridge signals
        if self._voice is not None:
            self._voice.on_transcript = lambda t: self._bridge.transcript_ready.emit(t)
            self._voice.on_tts_start = lambda: self._bridge.tts_started.emit()
            self._voice.on_tts_end = lambda: self._bridge.tts_ended.emit()
            self._voice.on_error = lambda m: self._bridge.voice_error.emit(m)
            self._voice.on_listening_start = lambda: self._bridge.listening_started.emit()
            self._voice.on_listening_end = lambda: self._bridge.listening_ended.emit()
            # Wake word: show the listening state (never open the chat window)
            self._voice.on_wake_word = lambda: self._bridge.listening_started.emit()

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
        self._screen_status_label = QLabel("")
        self._screen_status_label.setObjectName("statusLabel")
        self._screen_status_label.setVisible(self._screen is not None)
        header.addWidget(self._screen_status_label)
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

        # Mic button (push-to-talk) — only shown if voice engine present
        self._mic_btn = QPushButton("🎤")
        self._mic_btn.setFixedWidth(40)
        self._mic_btn.setToolTip("Push to talk (click once to start, once to stop)")
        self._mic_btn.setVisible(self._voice is not None)
        self._mic_btn.clicked.connect(self._toggle_mic)
        input_row.addWidget(self._mic_btn)

        # Screen analysis button (manual screenshot analysis)
        self._screen_btn = QPushButton("📸")
        self._screen_btn.setFixedWidth(40)
        self._screen_btn.setToolTip("Analyse the screen (takes one screenshot, local only)")
        self._screen_btn.setVisible(self._screen is not None)
        self._screen_btn.clicked.connect(lambda: self.analyse_screen())
        input_row.addWidget(self._screen_btn)

        root.addLayout(input_row)

        # --- Bottom row: clear + TTS toggle ---
        bottom_row = QHBoxLayout()

        clear_btn = QPushButton("Clear conversation")
        clear_btn.setStyleSheet(
            "QPushButton { background-color: #2a2a4a; color: #8888aa; "
            "border: 1px solid #3a3a5c; }"
            "QPushButton:hover { background-color: #3a3a5c; color: #e8e8f0; }"
        )
        clear_btn.clicked.connect(self._clear)
        bottom_row.addWidget(clear_btn)

        self._tts_btn = QPushButton("🔊 Voice on")
        self._tts_btn.setCheckable(True)
        self._tts_btn.setChecked(True)
        self._tts_btn.setVisible(self._voice is not None)
        self._tts_btn.setStyleSheet(
            "QPushButton { background-color: #2a2a4a; color: #8888aa; "
            "border: 1px solid #3a3a5c; }"
            "QPushButton:checked { background-color: #1a3a5a; color: #77bbff; }"
        )
        self._tts_btn.clicked.connect(self._toggle_tts)
        bottom_row.addWidget(self._tts_btn)

        root.addLayout(bottom_row)

        # Kick off status refresh
        self._refresh_status()
        self._refresh_screen_status()

    # ------------------------------------------------------------------
    # Send / receive
    # ------------------------------------------------------------------

    def _send(self) -> None:
        text = self._input.text().strip()
        if not text:
            return
        if self._thinking:
            self._add_bubble("Please wait — still finishing the previous request.", "assistant")
            return
        if self.on_user_activity is not None:
            try:
                self.on_user_activity()
            except Exception as exc:
                logger.debug("on_user_activity error: %s", exc)
        self._input.clear()
        # Recognise screen questions and route them to the vision model
        if self._is_screen_question(text):
            self._add_bubble(text, "user")
            self.analyse_screen(text)
            return
        # Route permitted computer automation commands (Phase 11)
        if self._automation is not None:
            active_app = getattr(self._brain, "_app_process", "") or ""
            handled, reply = self._automation.execute(text, active_app=active_app)
            if handled:
                self._add_bubble(text, "user")
                self._add_bubble(reply, "assistant")
                if not self._speak_if_enabled(reply):
                    self.animation_state_changed.emit("idle")
                return
        # Recognise online requests and route them to web research
        if self._researcher is not None and self._is_online_request(text):
            self._add_bubble(text, "user")
            self.search_online(text)
            return
        self._add_bubble(text, "user")
        self._set_ui_thinking(True)
        self.animation_state_changed.emit("thinking")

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
            self._allow_followup_after_response = False
        else:
            self._add_bubble(text, "assistant")
            self.animation_state_changed.emit("talking")
            # Speak the response if TTS is enabled and voice engine is ready
            if not self._speak_response(text):
                # No TTS — immediately return to idle after a short display delay
                self.animation_state_changed.emit("idle")

        self._refresh_status()

    @Slot(str)
    def _on_status_changed(self, status: str) -> None:
        self._update_status_label(status)

    # ------------------------------------------------------------------
    # Screen awareness (Phase 9)
    # ------------------------------------------------------------------

    @staticmethod
    def _is_screen_question(text: str) -> bool:
        """Return True when the user asks about the current screen."""
        import re as _re
        t = text.lower().strip()
        if _re.fullmatch(r"what(?:'s| is) this\??", t):
            return True
        phrases = (
            "what's on my screen",
            "what is on my screen",
            "whats on my screen",
            "what is on the screen",
            "what's on the screen",
            "whats on the screen",
            "what is on screen",
            "analyse my screen",
            "analyze my screen",
            "analyse the screen",
            "analyze the screen",
            "describe my screen",
            "look at my screen",
            "explain my screen",
            "read my screen",
            "see my screen",
            "can you see my screen",
            "what am i doing",
            "what i am doing",
            "what's going on",
            "whats going on",
            "what is going on",
            "what is happening on",
            "what's happening on",
            "what am i looking at",
            "what am i watching",
            "what did i open",
            "what have i opened",
            "what is open",
            "what's open",
            "which app is open",
            "what app is open",
            "what app am i",
            "screen check",
        )
        return any(p in t for p in phrases)

    def analyse_screen(self, question: str = "") -> None:
        """Trigger a manual screen capture + vision analysis."""
        if self._screen is None:
            self._add_bubble("⚠ Screen awareness is not available.", "error")
            return
        self._set_ui_thinking(True)
        self.animation_state_changed.emit("analyzing")
        self._screen.analyse(
            question,
            callback=lambda text, err: self._bridge.screen_ready.emit(text, err or ""),
            force=True,
        )

    def show_screen_result(self, text: str, error: str | None = None) -> None:
        """Show a screen analysis result (safe to call from any thread)."""
        self._bridge.screen_ready.emit(text, error or "")

    @Slot(str, str)
    def _on_screen_result(self, text: str, error: str) -> None:
        self._set_ui_thinking(False)
        self._refresh_screen_status()
        if error:
            self._add_bubble(f"⚠ {error}", "error")
            self.animation_state_changed.emit("idle")
            self._allow_followup_after_response = False
            return
        self._add_bubble(text, "assistant")
        self.animation_state_changed.emit("talking")
        if not self._speak_response(text):
            self.animation_state_changed.emit("idle")

    def _refresh_screen_status(self) -> None:
        if self._screen is not None:
            self._screen_status_label.setText(self._screen.status_text())

    def submit_text(self, text: str) -> None:
        """Programmatically send text through the normal routing path."""
        self._input.setText(text)
        self._send()

    def show_notice(self, text: str) -> None:
        """Show a silent notice bubble (no speech, no chat auto-open)."""
        self._bridge.notice.emit(text)

    @Slot(str)
    def _on_notice(self, text: str) -> None:
        if text.strip():
            self._add_bubble(text, "assistant")

    def _speak_if_enabled(self, text: str) -> bool:
        return self._speak_response(text[:600])

    def _speak_response(self, text: str) -> bool:
        allow_followup = self._allow_followup_after_response
        self._allow_followup_after_response = False
        if self._tts_enabled and self._voice is not None and self._voice.tts_ready:
            self._voice.speak(text, allow_followup=allow_followup)
            return True
        return False

    # ------------------------------------------------------------------
    # Online research (Phase 10)
    # ------------------------------------------------------------------

    @staticmethod
    def _clean_search_query(text: str) -> str:
        """Turn a spoken/typed request into a clean web search query."""
        import re
        q = (text or "").strip()
        q = re.sub(r"^(?:hey\s+shubh[,\s]+)", "", q, flags=re.IGNORECASE)
        q = re.sub(
            r"^(?:please\s+)?(?:can\s+you\s+)?(?:search(?:\s+the)?\s+(?:internet|web|online)?(?:\s+for)?|look\s+up|lookup|google|find)\s+",
            "", q, flags=re.IGNORECASE,
        )
        q = re.sub(
            r"\b(?:for\s+me|please|with\s+filters?|with\s+filter|for\s+filter)\b",
            "", q, flags=re.IGNORECASE,
        )
        q = re.sub(r"\s+", " ", q).strip(" .,?!")
        return q or (text or "").strip()

    @staticmethod
    def _is_online_request(text: str) -> bool:
        """Return True when the user asks for current or web information."""
        t = text.lower().strip()
        phrases = (
            "search the internet",
            "search the web",
            "search online",
            "web search",
            "look up",
            "lookup",
            "google ",
            "browse the web",
            "browse for",
            "search for",
            "search about",
            "search and tell me",
            "find info on",
            "find information",
            "tell me about",
            "who is ",
            "find jobs",
            "find a job",
            "find me a job",
            "job search",
            "jobs for me",
            "jobs in ",
            "jobs near",
            "current jobs",
            "job openings",
            "latest news",
            "latest version",
            "latest release",
            "latest python",
            "latest ai",
            "latest update",
            "latest tech",
            "latest framework",
            "current news",
            "current price",
            "current weather",
            "today's news",
            "todays news",
            "recent news",
            "what's new in",
            "whats new in",
            "weather in",
            "weather today",
            "search latest",
        )
        return any(p in t for p in phrases)

    def search_online(self, query: str) -> None:
        """Run an online search + summary in the background."""
        if self._researcher is None:
            self._add_bubble("⚠ Online research is not available.", "error")
            return
        self._set_ui_thinking(True)
        self._status_label.setText("searching the internet…")
        self.animation_state_changed.emit("searching")
        self._researcher.research(
            self._clean_search_query(query),
            callback=lambda text, err: self._bridge.online_ready.emit(text, err or ""),
        )

    @Slot(str, str)
    def _on_online_result(self, text: str, error: str) -> None:
        self._set_ui_thinking(False)
        if error:
            self._add_bubble(f"⚠ {error}", "error")
            self.animation_state_changed.emit("idle")
            self._allow_followup_after_response = False
            return
        self._add_bubble(text, "assistant")
        self.animation_state_changed.emit("talking")
        # Avoid reading long source URLs aloud.
        spoken = text.split("\n\nSources:")[0][:600]
        if not self._speak_response(spoken):
            self.animation_state_changed.emit("idle")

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
        self._thinking = thinking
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
        self._refresh_screen_status()
        # Remove all message bubbles from the scroll area
        while self._messages_layout.count():
            item = self._messages_layout.takeAt(0)
            if item.widget():
                item.widget().deleteLater()
        logger.info("Chat panel cleared.")

    # ------------------------------------------------------------------
    # Voice controls
    # ------------------------------------------------------------------

    def _toggle_mic(self) -> None:
        if self._voice is None:
            return
        if self._voice.is_listening:
            # Second click — do nothing, recording stops on silence automatically
            return
        self._voice.start_listening()

    def _toggle_tts(self, checked: bool) -> None:
        self._tts_enabled = checked
        self._tts_btn.setText("🔊 Voice on" if checked else "🔇 Voice off")

    @Slot(str)
    def _on_transcript(self, text: str) -> None:
        """STT finished — treat transcript as typed input (chat stays hidden)."""
        if self.on_user_activity is not None:
            try:
                self.on_user_activity()
            except Exception:
                pass
        self._mic_btn.setText("🎤")
        self._mic_btn.setEnabled(True)
        if text.strip():
            self._allow_followup_after_response = (
                self._voice is not None
                and not self._voice.last_capture_was_followup
            )
            self._input.setText(text)
            self._send()
        else:
            self._allow_followup_after_response = False

    @Slot()
    def _on_listening_started(self) -> None:
        if self._listening_active:
            return
        self._listening_active = True
        self._mic_btn.setText("⏺")
        self._mic_btn.setEnabled(True)
        self.animation_state_changed.emit("listening")
        self.listening_started.emit()

    @Slot()
    def _on_listening_ended(self) -> None:
        if not self._listening_active:
            return
        self._listening_active = False
        self._mic_btn.setText("🎤")
        self._mic_btn.setEnabled(True)
        self.listening_ended.emit()
        speaking = self._voice is not None and self._voice.is_speaking
        if not self._thinking and not speaking and self._voice is not None:
            self.animation_state_changed.emit("idle")

    @Slot()
    def _on_tts_started(self) -> None:
        self.animation_state_changed.emit("talking")

    @Slot()
    def _on_tts_ended(self) -> None:
        self.animation_state_changed.emit("idle")

    @Slot(str)
    def _on_voice_error(self, message: str) -> None:
        self._add_bubble(f"⚠ Voice: {message}", "error")
        self._mic_btn.setText("🎤")
        self._mic_btn.setEnabled(True)

    # ------------------------------------------------------------------
    # Close — hide instead of destroy so it can be re-opened
    # ------------------------------------------------------------------

    def closeEvent(self, event) -> None:  # type: ignore[override]
        event.ignore()
        self.hide()
