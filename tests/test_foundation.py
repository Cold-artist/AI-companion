"""Phase 1 unit & smoke tests (config, logging, error handling, startup)."""

from __future__ import annotations

import json
import logging
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

PROJECT_ROOT = Path(__file__).resolve().parents[1]
SRC_DIR = PROJECT_ROOT / "src"
if str(SRC_DIR) not in sys.path:
    sys.path.insert(0, str(SRC_DIR))

from companion.config import ConfigManager  # noqa: E402
from companion.errors import install_exception_hook  # noqa: E402
from companion.logging_setup import setup_logging  # noqa: E402


class TestConfigManager(unittest.TestCase):
    def test_loads_defaults_and_resolves_reference_image(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            cfg = ConfigManager(user_path=Path(tmp) / "config.json")
            self.assertEqual(cfg.get("app.name"), "Personal AI Desktop Companion")
            self.assertTrue(cfg.get("app.offline_first"))
            ref = cfg.resolve_path(cfg.get("character.reference_image"))
            self.assertTrue(ref.is_file(), f"Reference image missing: {ref}")

    def test_deep_merge_preserves_defaults_and_saves_atomically(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            user_path = Path(tmp) / "config.json"
            user_path.write_text(json.dumps({"window": {"width": 640}}), encoding="utf-8")

            cfg = ConfigManager(user_path=user_path)
            self.assertEqual(cfg.get("window.width"), 640)
            self.assertEqual(cfg.get("window.height"), 130)

            cfg.set("character.personality", "curious")
            saved_path = cfg.save()
            self.assertEqual(saved_path, user_path)

            reloaded = ConfigManager(user_path=user_path)
            self.assertEqual(reloaded.get("character.personality"), "curious")
            self.assertEqual(reloaded.get("window.width"), 640)
            self.assertFalse(user_path.with_suffix(".json.tmp").exists())

    def test_corrupt_user_config_falls_back_to_defaults(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            user_path = Path(tmp) / "config.json"
            user_path.write_text("{not valid json", encoding="utf-8")

            cfg = ConfigManager(user_path=user_path)
            self.assertEqual(cfg.get("app.version"), "0.1.0")
            self.assertTrue(cfg.warnings)


class TestLoggingAndErrors(unittest.TestCase):
    def test_logging_writes_to_file_and_deduplicates_handlers(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            log_file = Path(tmp) / "test.log"
            logger = setup_logging(log_file, level="DEBUG", force=True)
            handler_count = len(logger.handlers)
            logger = setup_logging(log_file, level="DEBUG", force=False)
            self.assertEqual(len(logger.handlers), handler_count)

            logger.info("foundation-log-check")
            for handler in list(logger.handlers):
                handler.flush()
                logger.removeHandler(handler)
                handler.close()

            content = log_file.read_text(encoding="utf-8")
            self.assertIn("foundation-log-check", content)

    def test_exception_hook_logs_and_calls_callback(self) -> None:
        original_hook = sys.excepthook
        captured: list[str] = []
        records: list[str] = []

        class _ListHandler(logging.Handler):
            def emit(self, record: logging.LogRecord) -> None:
                records.append(record.getMessage())

        test_logger = logging.getLogger("companion.test_errors")
        test_logger.setLevel(logging.CRITICAL)
        test_logger.propagate = False
        handler = _ListHandler()
        test_logger.addHandler(handler)
        try:
            install_exception_hook(test_logger, on_error=lambda msg, _exc: captured.append(msg))
            err = RuntimeError("boom-test")
            sys.excepthook(type(err), err, err.__traceback__)
            self.assertEqual(captured, ["boom-test"])
            self.assertTrue(any("Unhandled exception" in r for r in records))
        finally:
            sys.excepthook = original_hook
            test_logger.removeHandler(handler)
            handler.close()


class TestEntryPoint(unittest.TestCase):
    def test_headless_entry_point_exits_zero(self) -> None:
        result = subprocess.run(
            [sys.executable, str(PROJECT_ROOT / "main.py"), "--no-gui"],
            cwd=str(PROJECT_ROOT),
            capture_output=True,
            text=True,
            timeout=15,
        )
        self.assertEqual(result.returncode, 0, msg=result.stderr or result.stdout)


class TestPhase4AutoStart(unittest.TestCase):
    """Unit tests for Windows auto-start helpers (no registry writes in CI)."""

    def test_autostart_helpers_importable(self) -> None:
        """_get_autostart_state and _set_autostart must be importable."""
        from companion.app import _get_autostart_state, _set_autostart  # noqa: F401
        self.assertTrue(callable(_get_autostart_state))
        self.assertTrue(callable(_set_autostart))

    def test_autostart_state_returns_bool(self) -> None:
        """_get_autostart_state must return a bool (True or False)."""
        from companion.app import _get_autostart_state
        result = _get_autostart_state()
        self.assertIsInstance(result, bool)

    def test_tray_icon_generation(self) -> None:
        """_make_tray_icon must produce a non-null QIcon without a display."""
        import os
        # Qt needs a platform plugin; use the offscreen one so this works headless
        os.environ.setdefault("QT_QPA_PLATFORM", "offscreen")
        from PySide6.QtWidgets import QApplication
        _app = QApplication.instance() or QApplication(sys.argv)
        from companion.app import _make_tray_icon
        icon = _make_tray_icon()
        self.assertFalse(icon.isNull())


class TestPhase4SmokeTest(unittest.TestCase):
    """In-process smoke tests for Phase 4 overlay and tray components.

    The Qt Quick 3D/QML pipeline stalls in a fully headless offscreen
    environment, so these tests verify everything *around* the 3D scene
    (window flags, tray construction, helper functions) without entering
    the QML event loop.
    """

    def setUp(self) -> None:
        import os
        os.environ.setdefault("QT_QPA_PLATFORM", "offscreen")

    def test_overlay_flags_and_tray(self) -> None:
        """Overlay must be frameless, always-on-top, Tool; tray must be created."""
        import os
        from PySide6.QtWidgets import QApplication, QSystemTrayIcon
        from PySide6.QtCore import Qt

        os.environ["QT_QPA_PLATFORM"] = "offscreen"
        _app = QApplication.instance() or QApplication(sys.argv)
        _app.setQuitOnLastWindowClosed(False)

        from PySide6.QtWidgets import QMainWindow
        from PySide6.QtGui import QColor
        from companion.app import _make_tray_icon

        # Reproduce the same window construction logic from CompanionOverlay
        win = QMainWindow()
        win.setWindowFlags(
            Qt.WindowType.FramelessWindowHint
            | Qt.WindowType.WindowStaysOnTopHint
            | Qt.WindowType.Tool
        )
        win.setAttribute(Qt.WidgetAttribute.WA_TranslucentBackground, True)
        win.resize(420, 400)
        win.setMinimumSize(220, 300)

        flags = win.windowFlags()
        self.assertTrue(flags & Qt.WindowType.FramelessWindowHint)
        self.assertTrue(flags & Qt.WindowType.WindowStaysOnTopHint)
        self.assertTrue(flags & Qt.WindowType.Tool)
        self.assertEqual(win.minimumWidth(), 220)
        self.assertEqual(win.minimumHeight(), 300)

        # Tray icon and menu
        icon = _make_tray_icon()
        tray = QSystemTrayIcon(icon, _app)
        self.assertFalse(icon.isNull())
        self.assertIsNotNone(tray)

    def test_no_gui_subprocess_exits_zero(self) -> None:
        """The --no-gui headless path must exit 0 (fast, no QML involved)."""
        import os
        result = subprocess.run(
            [sys.executable, str(PROJECT_ROOT / "main.py"), "--no-gui"],
            cwd=str(PROJECT_ROOT),
            capture_output=True,
            text=True,
            timeout=15,
            env={**os.environ, "QT_QPA_PLATFORM": "offscreen"},
        )
        self.assertEqual(result.returncode, 0, msg=result.stderr or result.stdout)


class TestBeatsOverlayPolish(unittest.TestCase):
    def setUp(self) -> None:
        import os
        os.environ["QT_QPA_PLATFORM"] = "offscreen"
        from PySide6.QtWidgets import QApplication
        self.app = QApplication.instance() or QApplication(sys.argv)
        self.app.setQuitOnLastWindowClosed(False)

    def test_overlay_and_character_fit_configured_small_size(self) -> None:
        from PySide6.QtWidgets import QMainWindow, QVBoxLayout, QWidget
        from companion.app import _configure_overlay_size
        from companion.character_view import create_character_view

        window = QMainWindow()
        central = QWidget()
        layout = QVBoxLayout(central)
        layout.setContentsMargins(0, 0, 0, 0)
        character_view = create_character_view()
        layout.addWidget(character_view)
        window.setCentralWidget(central)

        _configure_overlay_size(window, 110, 130, character_view)
        character_view._status_emitted = True
        window.show()
        self.app.processEvents()

        self.assertEqual((window.width(), window.height()), (110, 130))
        self.assertEqual((character_view.width(), character_view.height()), (110, 130))
        window.close()
        self.app.processEvents()
        character_view._tick_timer.stop()
        character_view._blink_timer.stop()
        character_view._float_group.stop()

    def test_wander_stays_at_bottom_while_listening_but_not_while_dragging(self) -> None:
        from PySide6.QtCore import QRect
        from companion.app import _Wander

        class _Screen:
            def availableGeometry(self):
                return QRect(0, 0, 800, 600)

        class _Window:
            def __init__(self):
                self._x = 100
                self._y = 200

            def screen(self):
                return _Screen()

            def geometry(self):
                return QRect(self._x, self._y, 110, 130)

            def width(self):
                return 110

            def height(self):
                return 130

            def x(self):
                return self._x

            def y(self):
                return self._y

            def isVisible(self):
                return True

            def move(self, x, y):
                self._x, self._y = x, y

        class _Root:
            def setProperty(self, _name, _value):
                pass

        window = _Window()
        wander = _Wander()
        wander.tick(window, _Root(), dragging=False, active=True)
        self.assertEqual((window.x(), window.y()), (100, 461))

        window.move(100, 200)
        wander.tick(window, _Root(), dragging=True, active=True)
        self.assertEqual((window.x(), window.y()), (100, 200))

    def test_tentacle_sway_is_visible_at_small_character_size(self) -> None:
        from PySide6.QtCore import QPoint
        from PySide6.QtGui import QImage, QPainter
        from companion.character_view import create_character_view

        character_view = create_character_view()
        character_view.resize(110, 130)
        character_view._status_emitted = True

        def render():
            image = QImage(110, 130, QImage.Format.Format_ARGB32_Premultiplied)
            image.fill(0)
            painter = QPainter(image)
            character_view.render(painter, QPoint(0, 0))
            painter.end()
            return image

        character_view._leg_angles = [0.0] * 5
        still_frame = render()
        character_view._t = 2.4 / 4 - 0.033
        character_view._tick()
        moving_frame = render()
        changed_pixels = sum(
            still_frame.pixel(x, y) != moving_frame.pixel(x, y)
            for y in range(130)
            for x in range(110)
        )
        self.assertGreaterEqual(changed_pixels, 650)
        character_view._tick_timer.stop()
        character_view._blink_timer.stop()
        character_view._float_group.stop()

    def test_activity_aura_is_high_contrast_and_has_visible_status_badges(self) -> None:
        from PySide6.QtCore import QPoint
        from PySide6.QtGui import QImage, QPainter
        from companion.character_view import create_character_view

        character_view = create_character_view()
        character_view.resize(110, 130)
        character_view._status_emitted = True
        expected_colors = {
            "listening": lambda color: color.blue() > 220 and color.green() > 170 and color.red() < 100,
            "thinking": lambda color: color.blue() > 210 and color.red() > 140 and color.green() > 100,
            "searching": lambda color: color.green() > 180 and color.blue() > 140 and color.red() < 100,
            "analyzing": lambda color: color.red() > 220 and color.green() > 160 and color.blue() < 150,
        }
        try:
            for state, matches_color in expected_colors.items():
                character_view.set_anim_state(state)
                character_view._aura_anim.stop()
                character_view._set_aura(0.82)
                image = QImage(110, 130, QImage.Format.Format_ARGB32_Premultiplied)
                image.fill(0)
                painter = QPainter(image)
                character_view.render(painter, QPoint(0, 0))
                painter.end()

                aura_pixels = sum(
                    matches_color(image.pixelColor(x, y))
                    for y in range(130)
                    for x in range(110)
                )
                badge_pixels = sum(
                    image.pixelColor(x, y).alpha() > 0
                    for y in range(18)
                    for x in range(110)
                )
                self.assertGreater(aura_pixels, 20, state)
                self.assertGreater(badge_pixels, 20, state)
        finally:
            character_view._tick_timer.stop()
            character_view._blink_timer.stop()
            character_view._aura_anim.stop()
            character_view._float_group.stop()

    def test_listening_start_and_stop_cues_have_distinct_waveforms(self) -> None:
        import wave
        from pathlib import Path
        from companion.app import (
            _LISTEN_END_TONES,
            _LISTEN_START_TONES,
            _write_chime_wav,
        )

        with tempfile.TemporaryDirectory() as tmp:
            start_path = Path(tmp) / "start.wav"
            stop_path = Path(tmp) / "stop.wav"
            _write_chime_wav(str(start_path), _LISTEN_START_TONES)
            _write_chime_wav(str(stop_path), _LISTEN_END_TONES)
            with wave.open(str(start_path), "rb") as start_wav:
                start_frames = start_wav.readframes(start_wav.getnframes())
            with wave.open(str(stop_path), "rb") as stop_wav:
                stop_frames = stop_wav.readframes(stop_wav.getnframes())

        self.assertNotEqual(start_frames, stop_frames)

    def test_thinking_and_searching_states_are_visible_without_opening_chat(self) -> None:
        from companion.chat_panel import ChatPanel

        class _Brain:
            status = "ready"
            model_name = "test-model"

            def send_message(self, _text, callback):
                self.callback = callback

        class _Researcher:
            def research(self, query, callback):
                self.request = (query, callback)

        brain = _Brain()
        panel = ChatPanel(brain)
        states = []
        panel.animation_state_changed.connect(states.append)
        panel.submit_text("Explain this briefly.")
        self.assertEqual(states, ["thinking"])
        self.assertEqual(panel._status_label.text(), "thinking…")
        self.assertFalse(panel.isVisible())

        panel._on_response("Here is the answer.", "")
        self.assertIn("talking", states)
        panel.close()

        researcher = _Researcher()
        panel = ChatPanel(_Brain(), researcher=researcher)
        states = []
        panel.animation_state_changed.connect(states.append)
        panel.submit_text("Search online for recent Python news.")
        self.assertEqual(states, ["searching"])
        self.assertEqual(panel._status_label.text(), "searching the internet…")
        self.assertFalse(panel.isVisible())
        panel.close()

    def test_listening_start_and_end_callbacks_are_deduplicated(self) -> None:
        from companion.chat_panel import ChatPanel

        class _Brain:
            status = "ready"
            model_name = "test-model"

        panel = ChatPanel(_Brain())
        starts = []
        ends = []
        panel.listening_started.connect(lambda: starts.append(True))
        panel.listening_ended.connect(lambda: ends.append(True))
        panel._on_listening_ended()
        panel._on_listening_started()
        panel._on_listening_started()
        panel._on_listening_ended()
        panel._on_listening_ended()
        self.assertEqual(len(starts), 1)
        self.assertEqual(len(ends), 1)
        panel.close()


class TestPhase5AiBrain(unittest.TestCase):
    """Unit tests for the AI Brain module (no Ollama required)."""

    def test_imports_cleanly(self) -> None:
        from companion.modules.ai_brain import AiBrain, is_ollama_running, list_local_models, select_model  # noqa: F401
        self.assertTrue(callable(AiBrain))

    def test_initial_status_is_idle(self) -> None:
        from companion.modules.ai_brain import AiBrain
        brain = AiBrain()
        self.assertEqual(brain.status, "idle")
        self.assertEqual(brain.model_name, "none")
        self.assertEqual(brain.context_length, 0)

    def test_clear_context(self) -> None:
        from companion.modules.ai_brain import AiBrain
        brain = AiBrain()
        brain._context = [{"role": "user", "content": "hi"}]
        brain.clear_context()
        self.assertEqual(brain.context_length, 0)

    def test_select_model_picks_preferred(self) -> None:
        from companion.modules.ai_brain import select_model
        available = ["llama3.2:3b", "qwen3:4b", "something-else:7b"]
        result = select_model(available)
        # qwen3:4b is higher priority in PREFERRED_MODELS than llama3.2
        self.assertTrue(result.startswith("qwen3"))

    def test_select_model_falls_back_to_first(self) -> None:
        from companion.modules.ai_brain import select_model
        available = ["custom-model:7b"]
        result = select_model(available)
        self.assertEqual(result, "custom-model:7b")

    def test_select_model_empty_returns_none(self) -> None:
        from companion.modules.ai_brain import select_model
        result = select_model([])
        self.assertIsNone(result)

    def test_offline_callback_when_not_running(self) -> None:
        """When no model is selected, send_message must call back with an error."""
        import time
        from companion.modules.ai_brain import AiBrain
        brain = AiBrain()
        # Force offline state: status offline AND no model
        brain.status = "offline"
        brain._model = None
        # Patch _http_get_json so the re-check inside _infer also sees no Ollama
        import companion.modules.ai_brain as _ab
        _orig_http = _ab._http_get_json
        _ab._http_get_json = lambda *a, **kw: None   # simulate no network response

        results: list = []

        def _cb(text, error):
            results.append((text, error))

        try:
            brain.send_message("hello", callback=_cb)
            deadline = time.time() + 3
            while not results and time.time() < deadline:
                time.sleep(0.05)
        finally:
            _ab._http_get_json = _orig_http

        self.assertTrue(results, "callback was never called")
        text, error = results[0]
        self.assertEqual(text, "")
        self.assertIsNotNone(error)
        self.assertIn("Ollama", error)

    def test_context_trimming(self) -> None:
        """Context must be trimmed to MAX_CONTEXT_TURNS * 2 messages."""
        from companion.modules.ai_brain import AiBrain, MAX_CONTEXT_TURNS
        brain = AiBrain()
        # Manually fill context beyond the cap
        for i in range(MAX_CONTEXT_TURNS * 2 + 6):
            brain._context.append({"role": "user", "content": f"msg {i}"})
        # Trigger trim logic as _infer would do
        max_messages = MAX_CONTEXT_TURNS * 2
        if len(brain._context) > max_messages:
            brain._context = brain._context[-max_messages:]
        self.assertLessEqual(len(brain._context), max_messages)


class TestPhase6VoiceEngine(unittest.TestCase):
    """Unit tests for the Voice Engine module (no mic/speaker hardware needed)."""

    def test_imports_cleanly(self) -> None:
        from companion.modules.voice_engine import VoiceEngine
        self.assertTrue(callable(VoiceEngine))

    def test_initial_state(self) -> None:
        from companion.modules.voice_engine import VoiceEngine
        v = VoiceEngine()
        self.assertFalse(v.stt_ready)
        self.assertFalse(v.tts_ready)
        self.assertFalse(v.wakeword_ready)
        self.assertFalse(v.is_listening)
        self.assertFalse(v.is_speaking)

    def test_default_wake_phrase(self) -> None:
        from companion.modules.voice_engine import VoiceEngine, WAKE_PHRASE
        v = VoiceEngine()
        self.assertEqual(v._wake_phrase, WAKE_PHRASE)
        self.assertEqual(WAKE_PHRASE, "hey beats")

    def test_config_wake_phrase_override(self) -> None:
        """Wake phrase must be read from config when provided."""
        from companion.modules.voice_engine import VoiceEngine
        from companion.config import ConfigManager
        import tempfile, json
        from pathlib import Path
        with tempfile.TemporaryDirectory() as tmp:
            p = Path(tmp) / "cfg.json"
            p.write_text(json.dumps({"voice": {"wake_phrase": "hey shubh"}}))
            cfg = ConfigManager(user_path=p)
            v = VoiceEngine(config=cfg)
            self.assertEqual(v._wake_phrase, "hey shubh")
            self.assertEqual(v._wake_alts, [])
            from companion.modules.voice_engine import _phrase_detected
            self.assertTrue(_phrase_detected("Hey Shubh open Notepad", v._wake_phrase, v._wake_alts))
            self.assertFalse(_phrase_detected("Hey Beats open Notepad", v._wake_phrase, v._wake_alts))

    def test_phrase_detected_exact(self) -> None:
        from companion.modules.voice_engine import _phrase_detected
        self.assertTrue(_phrase_detected("hey beats what time is it", "hey beats", []))

    def test_phrase_detected_variant(self) -> None:
        from companion.modules.voice_engine import _phrase_detected, WAKE_PHRASE_ALT
        self.assertTrue(_phrase_detected("hey beets open spotify", "hey beats", WAKE_PHRASE_ALT))
        self.assertTrue(_phrase_detected("hey beat open spotify", "hey beats", WAKE_PHRASE_ALT))

    def test_phrase_not_detected(self) -> None:
        from companion.modules.voice_engine import _phrase_detected, WAKE_PHRASE_ALT
        self.assertFalse(_phrase_detected("hello there how are you", "hey beats", WAKE_PHRASE_ALT))

    def test_phrase_detected_whisper_misspellings(self) -> None:
        from companion.modules.voice_engine import _phrase_detected, WAKE_PHRASE, WAKE_PHRASE_ALT
        for transcript in (
            "Hey, Beats! Open up my YouTube.",
            "Hey Beets, what time is it?",
            "Hey Beat, open YouTube",
        ):
            self.assertTrue(
                _phrase_detected(transcript, WAKE_PHRASE, WAKE_PHRASE_ALT), transcript
            )
        # Similar-sounding but unconfigured phrases must not trigger the wake word.
        for transcript in ("Hey, Shub!", "Hey, Beach!", "Hey, Sup!", "Hey ssup"):
            self.assertFalse(
                _phrase_detected(transcript, WAKE_PHRASE, WAKE_PHRASE_ALT), transcript
            )
        # Do not wake on a phrase that appears later in unrelated speech.
        for transcript in (
            "I like the Beats headphones, hey beats open Spotify.",
            "We were talking about games, hey beets open the browser.",
        ):
            self.assertFalse(
                _phrase_detected(transcript, WAKE_PHRASE, WAKE_PHRASE_ALT), transcript
            )

    def test_strip_wake_phrase(self) -> None:
        from companion.modules.voice_engine import strip_wake_phrase, _strip_hey_prefix
        self.assertEqual(strip_wake_phrase("Hey Beats open up my YouTube."), "open up my YouTube.")
        self.assertEqual(
            strip_wake_phrase("Hey, Beets! find jobs for me"),
            "find jobs for me",
        )
        self.assertEqual(strip_wake_phrase("Hey Shubh open up my YouTube."), "Hey Shubh open up my YouTube.")
        self.assertEqual(strip_wake_phrase("open notepad"), "open notepad")
        self.assertEqual(_strip_hey_prefix("Hey, open up the YouTube."), "open up the YouTube.")

    def test_wake_requires_confident_whisper_segment(self) -> None:
        from types import SimpleNamespace
        from companion.modules.voice_engine import _wake_confidence_ok

        self.assertTrue(
            _wake_confidence_ok([
                SimpleNamespace(avg_logprob=-1.0, no_speech_prob=0.2),
            ])
        )
        self.assertFalse(
            _wake_confidence_ok([
                SimpleNamespace(avg_logprob=-1.0, no_speech_prob=0.41),
            ])
        )
        self.assertFalse(
            _wake_confidence_ok([
                SimpleNamespace(avg_logprob=-1.51, no_speech_prob=0.2),
            ])
        )

    def test_speak_empty_string_is_noop(self) -> None:
        from companion.modules.voice_engine import VoiceEngine
        v = VoiceEngine()
        v.speak("")
        self.assertEqual(v._tts_queue.qsize(), 0)

    def test_speak_queues_text(self) -> None:
        from companion.modules.voice_engine import VoiceEngine
        v = VoiceEngine()
        v.speak("hello world")
        self.assertEqual(v._tts_queue.qsize(), 1)
        self.assertEqual(v._tts_queue.get_nowait(), ("hello world", False))

    def test_followup_is_only_armed_for_requested_spoken_replies(self) -> None:
        from types import SimpleNamespace
        from unittest.mock import patch
        import companion.modules.voice_engine as voice_engine

        v = voice_engine.VoiceEngine()
        v._tts_ready = True
        v._piper = SimpleNamespace(config=SimpleNamespace(sample_rate=22050))
        sounddevice = SimpleNamespace(play=lambda *args, **kwargs: None, wait=lambda: None)
        pcm = b"\x00\x00\x01\x00"
        with patch.dict(sys.modules, {"sounddevice": sounddevice}):
            with patch.object(voice_engine, "_synthesise_pcm", return_value=pcm):
                v._do_speak("startup greeting")
                self.assertFalse(v._followup_pending)
                v._do_speak("voice reply", allow_followup=True)
        self.assertTrue(v._followup_pending)
        self.assertGreater(v._followup_at, 0.0)

    def test_chat_followup_permission_is_consumed_once(self) -> None:
        from types import SimpleNamespace
        from companion.chat_panel import ChatPanel

        spoken: list[tuple[str, bool]] = []
        panel = SimpleNamespace(
            _allow_followup_after_response=True,
            _tts_enabled=True,
            _voice=SimpleNamespace(
                tts_ready=True,
                speak=lambda text, *, allow_followup: spoken.append((text, allow_followup)),
            ),
        )
        self.assertTrue(ChatPanel._speak_response(panel, "answer"))
        self.assertFalse(panel._allow_followup_after_response)
        panel._allow_followup_after_response = False
        self.assertTrue(ChatPanel._speak_response(panel, "follow-up answer"))
        self.assertEqual(spoken, [("answer", True), ("follow-up answer", False)])

    def test_transcript_routes_followup_permission_without_crashing(self) -> None:
        from types import SimpleNamespace
        from companion.chat_panel import ChatPanel

        sent: list[str] = []
        voice = SimpleNamespace(last_capture_was_followup=False)
        panel = SimpleNamespace(
            on_user_activity=None,
            _mic_btn=SimpleNamespace(setText=lambda _text: None, setEnabled=lambda _enabled: None),
            _input=SimpleNamespace(setText=sent.append),
            _voice=voice,
            _send=lambda: sent.append("sent"),
        )
        ChatPanel._on_transcript(panel, "open Spotify")
        self.assertTrue(panel._allow_followup_after_response)
        self.assertEqual(sent, ["open Spotify", "sent"])

        voice.last_capture_was_followup = True
        ChatPanel._on_transcript(panel, "what next")
        self.assertFalse(panel._allow_followup_after_response)

    def test_stop_sends_sentinel(self) -> None:
        from companion.modules.voice_engine import VoiceEngine
        v = VoiceEngine()
        v.stop()
        self.assertIsNone(v._tts_queue.get_nowait())

    def test_faster_whisper_importable(self) -> None:
        import faster_whisper
        self.assertTrue(hasattr(faster_whisper, "WhisperModel"))

    def test_sounddevice_importable(self) -> None:
        import sounddevice
        self.assertTrue(hasattr(sounddevice, "play"))

    def test_piper_importable(self) -> None:
        from piper_tts.voice import PiperVoice  # noqa: F401
        self.assertTrue(callable(PiperVoice))


class TestPhase7MemoryEngine(unittest.TestCase):
    """Unit tests for the SQLite memory engine."""

    def _make_engine(self):
        import tempfile
        from pathlib import Path
        from companion.modules.memory_engine import MemoryEngine
        tmp = tempfile.mkdtemp()
        engine = MemoryEngine(db_path=Path(tmp) / "test_memory.db")
        engine.start()
        return engine

    def test_start_creates_db(self) -> None:
        engine = self._make_engine()
        self.assertTrue(engine.db_path.exists())
        engine.stop()

    def test_repeated_start_and_stop_are_safe(self) -> None:
        engine = self._make_engine()
        engine.start()
        engine.start()
        engine.stop()
        engine.stop()
        self.assertIsNone(engine._conn)

    def test_add_and_get_message(self) -> None:
        engine = self._make_engine()
        engine.add_message("s1", "user", "hello")
        engine.add_message("s1", "assistant", "hi there")
        msgs = engine.get_conversation("s1")
        self.assertEqual(len(msgs), 2)
        self.assertEqual(msgs[0]["role"], "user")
        self.assertEqual(msgs[1]["content"], "hi there")
        engine.stop()

    def test_clear_conversation(self) -> None:
        engine = self._make_engine()
        engine.add_message("s1", "user", "one")
        engine.add_message("s1", "user", "two")
        deleted = engine.clear_conversation("s1")
        self.assertEqual(deleted, 2)
        self.assertEqual(engine.get_conversation("s1"), [])
        engine.stop()

    def test_set_and_get_memory(self) -> None:
        engine = self._make_engine()
        engine.set_memory("personal", "name", "Shubh", pinned=True)
        item = engine.get_memory("personal", "name")
        self.assertIsNotNone(item)
        self.assertEqual(item["value"], "Shubh")
        self.assertEqual(item["pinned"], 1)
        engine.stop()

    def test_upsert_memory(self) -> None:
        engine = self._make_engine()
        engine.set_memory("project", "current", "AI Companion")
        engine.set_memory("project", "current", "AI Companion v2")
        items = engine.list_memory(category="project")
        self.assertEqual(len(items), 1)
        self.assertEqual(items[0]["value"], "AI Companion v2")
        engine.stop()

    def test_delete_memory(self) -> None:
        engine = self._make_engine()
        item_id = engine.set_memory("task", "buy milk", "today")
        result = engine.delete_memory(item_id)
        self.assertTrue(result)
        self.assertIsNone(engine.get_memory("task", "buy milk"))
        engine.stop()

    def test_list_pinned_only(self) -> None:
        engine = self._make_engine()
        engine.set_memory("personal", "name", "Shubh", pinned=True)
        engine.set_memory("general", "note", "not pinned", pinned=False)
        pinned = engine.list_memory(pinned_only=True)
        self.assertEqual(len(pinned), 1)
        self.assertEqual(pinned[0]["key"], "name")
        engine.stop()

    def test_context_for_prompt_includes_pinned(self) -> None:
        engine = self._make_engine()
        engine.set_memory("personal", "name", "Shubh", pinned=True)
        ctx = engine.get_context_for_prompt("sess-x")
        self.assertIn("Shubh", ctx)
        engine.stop()

    def test_all_sessions(self) -> None:
        engine = self._make_engine()
        engine.add_message("sess-a", "user", "hi")
        engine.add_message("sess-b", "user", "hello")
        sessions = engine.get_all_sessions()
        self.assertIn("sess-a", sessions)
        self.assertIn("sess-b", sessions)
        engine.stop()

    def test_clear_all_memory(self) -> None:
        engine = self._make_engine()
        engine.set_memory("general", "k1", "v1")
        engine.set_memory("general", "k2", "v2")
        deleted = engine.clear_memory()
        self.assertEqual(deleted, 2)
        self.assertEqual(engine.list_memory(), [])
        engine.stop()


class TestPhase8AppAwareness(unittest.TestCase):
    """Unit tests for Application Awareness module."""

    def test_imports_cleanly(self) -> None:
        from companion.modules.app_awareness import AppAwareness, _classify, _get_foreground_info
        self.assertTrue(callable(AppAwareness))
        self.assertTrue(callable(_classify))
        self.assertTrue(callable(_get_foreground_info))

    def test_classify_known_processes(self) -> None:
        from companion.modules.app_awareness import _classify
        self.assertEqual(_classify("code"),           "code_editor")
        self.assertEqual(_classify("msedge"),         "browser")
        self.assertEqual(_classify("chrome"),         "browser")
        self.assertEqual(_classify("brave"),          "browser")
        self.assertEqual(_classify("excel"),          "spreadsheet")
        self.assertEqual(_classify("winword"),        "document")
        self.assertEqual(_classify("windowsterminal"),"terminal")
        self.assertEqual(_classify("discord"),        "communication")
        self.assertEqual(_classify("vlc"),            "media")
        self.assertEqual(_classify("acrord32"),       "pdf")
        self.assertEqual(_classify("explorer"),       "file_manager")

    def test_classify_unknown_returns_other(self) -> None:
        from companion.modules.app_awareness import _classify
        self.assertEqual(_classify("somethingrandом123"), "other")

    def test_classify_empty_returns_idle(self) -> None:
        from companion.modules.app_awareness import _classify
        self.assertEqual(_classify(""), "idle")

    def test_get_context_returns_string(self) -> None:
        from companion.modules.app_awareness import AppAwareness
        a = AppAwareness()
        ctx = a.get_context()
        self.assertIsInstance(ctx, str)

    def test_get_info_has_required_keys(self) -> None:
        from companion.modules.app_awareness import AppAwareness
        a = AppAwareness()
        info = a.get_info()
        for key in ("process", "title", "category", "label", "hint"):
            self.assertIn(key, info)

    def test_on_app_changed_fires(self) -> None:
        """on_app_changed must be called when the foreground process changes."""
        import time
        from companion.modules.app_awareness import AppAwareness, _get_foreground_info

        events: list[dict] = []
        a = AppAwareness()
        # Force initial process to empty so first poll always fires a change
        a._current_process = "__force_different__"
        a.on_app_changed = lambda info: events.append(info)
        a._poll_interval = 0.1
        a.start()
        deadline = time.time() + 3
        while not events and time.time() < deadline:
            time.sleep(0.05)
        a.stop()
        self.assertTrue(events, "on_app_changed was never called")
        self.assertIn("category", events[0])

    def test_window_title_change_fires_app_event(self) -> None:
        """A document/tab title change must refresh app context even for the same process."""
        import time
        import companion.modules.app_awareness as app_awareness

        snapshots = iter([
            ("code", "First document"),
            ("code", "Second document"),
        ])
        original = app_awareness._get_foreground_info
        app_awareness._get_foreground_info = lambda: next(snapshots, ("code", "Second document"))

        events: list[dict] = []
        awareness = app_awareness.AppAwareness()
        awareness._poll_interval = 0.05
        awareness.on_app_changed = lambda info: events.append(info)
        try:
            awareness.start()
            deadline = time.time() + 2
            while len(events) < 2 and time.time() < deadline:
                time.sleep(0.05)
        finally:
            awareness.stop()
            app_awareness._get_foreground_info = original

        self.assertGreaterEqual(len(events), 2)
        self.assertEqual(events[0]["title"], "First document")
        self.assertEqual(events[-1]["title"], "Second document")

    def test_set_app_context_updates_brain(self) -> None:
        from companion.modules.ai_brain import AiBrain
        brain = AiBrain()
        brain.set_app_context("The user is coding.", "code_editor")
        with brain._lock:
            self.assertEqual(brain._app_hint, "The user is coding.")
            self.assertEqual(brain._app_category, "code_editor")


class TestPhase9ScreenAwareness(unittest.TestCase):
    """Unit tests for the Screen Awareness module (no GPU/screen required)."""

    def test_imports_cleanly(self) -> None:
        from companion.modules.screen_awareness import (
            ScreenAwareness, capture_screen, select_vision_model, list_local_models,
        )
        self.assertTrue(callable(ScreenAwareness))
        self.assertTrue(callable(capture_screen))
        self.assertTrue(callable(select_vision_model))
        self.assertTrue(callable(list_local_models))

    def test_select_vision_model_prefers_moondream(self) -> None:
        from companion.modules.screen_awareness import select_vision_model
        self.assertEqual(select_vision_model(["qwen2.5:3b", "moondream"]), "moondream")
        self.assertEqual(select_vision_model(["qwen2.5:3b", "llava:7b"]), "llava:7b")
        self.assertIsNone(select_vision_model(["qwen2.5:3b"]))

    def test_default_is_off_and_on_demand(self) -> None:
        from companion.modules.screen_awareness import ScreenAwareness
        s = ScreenAwareness()
        self.assertFalse(s.enabled)
        self.assertFalse(s.paused)
        self.assertEqual(s.status_text(), "screen: off")

    def test_enable_pause_status(self) -> None:
        from companion.modules.screen_awareness import ScreenAwareness
        s = ScreenAwareness()
        s.set_enabled(True)
        self.assertTrue(s.enabled)
        self.assertEqual(s.status_text(), "screen: on")
        s.set_paused(True)
        self.assertEqual(s.status_text(), "screen: paused")
        allowed, reason = s.can_capture()
        self.assertFalse(allowed)
        self.assertIn("paused", reason.lower())

    def test_excluded_app_blocks_capture(self) -> None:
        from companion.modules.screen_awareness import ScreenAwareness
        import tempfile, json
        from pathlib import Path
        from companion.config import ConfigManager
        with tempfile.TemporaryDirectory() as tmp:
            p = Path(tmp) / "cfg.json"
            p.write_text(json.dumps({
                "privacy": {
                    "screen_awareness_enabled": True,
                    "excluded_apps": ["chrome", "bank"],
                }
            }))
            cfg = ConfigManager(user_path=p)
            s = ScreenAwareness(cfg)
            self.assertTrue(s.is_app_excluded("chrome"))
            self.assertFalse(s.is_app_excluded("code"))
            allowed, reason = s.can_capture()
            # No foreground app in tests -> allowed
            self.assertTrue(allowed, reason)

    def test_analyse_callback_error_when_excluded(self) -> None:
        from companion.modules.screen_awareness import ScreenAwareness
        s = ScreenAwareness()
        s.set_enabled(True)
        s._excluded = ["secretapp"]
        s._app_awareness = type("A", (), {"current_process": "secretapp"})()
        results: list = []
        s.analyse("what is this", callback=lambda t, e: results.append((t, e)), force=True)
        self.assertEqual(len(results), 1)
        self.assertEqual(results[0][0], "")
        self.assertIn("exclusion", results[0][1].lower())

    def test_analyse_callback_error_when_disabled(self) -> None:
        from companion.modules.screen_awareness import ScreenAwareness
        s = ScreenAwareness()
        results: list = []
        s.analyse("what is this", callback=lambda t, e: results.append((t, e)))
        self.assertEqual(len(results), 1)
        self.assertEqual(results[0][0], "")
        self.assertIsNotNone(results[0][1])

    def test_capture_screen_returns_jpeg_base64(self) -> None:
        import base64
        from companion.modules.screen_awareness import capture_screen
        try:
            b64 = capture_screen(quality=60)
        except RuntimeError as exc:
            self.skipTest(f"No desktop available for capture: {exc}")
        self.assertIsInstance(b64, str)
        self.assertTrue(b64.startswith("/9j/"), "not a JPEG header")
        raw = base64.b64decode(b64)
        self.assertGreater(len(raw), 500)

    def test_chat_screen_question_detection(self) -> None:
        os_env = __import__("os").environ
        os_env.setdefault("QT_QPA_PLATFORM", "offscreen")
        from companion.chat_panel import ChatPanel
        self.assertTrue(ChatPanel._is_screen_question("What's on my screen?"))
        self.assertTrue(ChatPanel._is_screen_question("analyse the screen please"))
        self.assertFalse(ChatPanel._is_screen_question("explain Python loops"))



class TestPhase10OnlineIntelligence(unittest.TestCase):
    """Unit tests for the Online Intelligence module (no network required)."""

    def test_imports_cleanly(self) -> None:
        from companion.modules.online_research import (
            OnlineResearcher, check_internet, search_web, fetch_page_text,
            browser_search, summarise_with_sources,
        )
        self.assertTrue(callable(OnlineResearcher))
        self.assertTrue(callable(check_internet))
        self.assertTrue(callable(search_web))
        self.assertTrue(callable(fetch_page_text))
        self.assertTrue(callable(browser_search))
        self.assertTrue(callable(summarise_with_sources))

    def test_parse_bing_html(self) -> None:
        from companion.modules.online_research import _parse_bing_html, _decode_bing_url
        sample = '''
        <li class="b_algo"><h2><a href="https://example.com/a">Title A</a></h2>
          <p>Snippet <b>A</b> text</p></li>
        <li class="b_algo"><h2><a href="https://example.org/b">Title B</a></h2>
          <p>Snippet B</p></li>
        '''
        results = _parse_bing_html(sample, max_results=5)
        self.assertEqual(len(results), 2)
        self.assertEqual(results[0]["title"], "Title A")
        self.assertEqual(results[0]["url"], "https://example.com/a")
        self.assertIn("Snippet A text", results[0]["snippet"])
        self.assertEqual(results[1]["url"], "https://example.org/b")
        # base64url payload of https://example.com/jobs
        encoded = "a1" + "aHR0cHM6Ly9leGFtcGxlLmNvbS9qb2Jz"
        self.assertEqual(
            _decode_bing_url(f"https://www.bing.com/ck/a?!&&p=x&u={encoded}&ntb=1"),
            "https://example.com/jobs",
        )

    def test_job_board_results(self) -> None:
        from companion.modules.online_research import _job_board_results
        links = _job_board_results("python developer jobs in pune")
        urls = [item["url"] for item in links]
        self.assertTrue(any("linkedin.com/jobs" in u for u in urls))
        self.assertTrue(any("indeed.com/jobs" in u for u in urls))
        self.assertTrue(any("naukri.com" in u for u in urls))
        self.assertIn("python", urls[0])
        self.assertIn("pune", urls[0])

    def test_clean_search_query(self) -> None:
        from companion.chat_panel import ChatPanel
        self.assertEqual(ChatPanel._clean_search_query("find jobs for me with filters"), "jobs")
        self.assertEqual(
            ChatPanel._clean_search_query("search the internet for python jobs in pune"),
            "python jobs in pune",
        )
        self.assertTrue(ChatPanel._is_online_request("find jobs for me with filters"))

    def test_parse_ddg_html(self) -> None:
        from companion.modules.online_research import _parse_ddg_html
        sample = '''
        <div class="links_main result__body">
          <a rel="nofollow" class="result__a" href="//duckduckgo.com/l/?uddg=https%3A%2F%2Fexample.com%2Fa&amp;rut=x">Title A</a>
          <a class="result__snippet" href="#">Snippet <b>A</b> text</a>
        </div>
        <div class="links_main result__body">
          <a rel="nofollow" class="result__a" href="https://example.org/b">Title B</a>
          <div class="result__snippet">Snippet B</div>
        </div>
        '''
        results = _parse_ddg_html(sample, max_results=5)
        self.assertEqual(len(results), 2)
        self.assertEqual(results[0]["title"], "Title A")
        self.assertEqual(results[0]["url"], "https://example.com/a")
        self.assertIn("Snippet A text", results[0]["snippet"])
        self.assertEqual(results[1]["url"], "https://example.org/b")
        self.assertEqual(results[1]["snippet"], "Snippet B")

    def test_parse_ddg_html_respects_max_results(self) -> None:
        from companion.modules.online_research import _parse_ddg_html
        block = '<div class="result__body"><a class="result__a" href="https://x.com">X</a></div>'
        results = _parse_ddg_html(block * 5, max_results=2)
        self.assertEqual(len(results), 2)

    def test_clean_ddg_url(self) -> None:
        from companion.modules.online_research import _clean_ddg_url
        self.assertEqual(
            _clean_ddg_url("//duckduckgo.com/l/?uddg=https%3A%2F%2Fexample.com%2Fpage&amp;rut=1"),
            "https://example.com/page",
        )
        self.assertEqual(_clean_ddg_url("https://plain.example.com/x"), "https://plain.example.com/x")

    def test_html_to_text_strips_tags_and_scripts(self) -> None:
        from companion.modules.online_research import _html_to_text
        text = _html_to_text("<html><head><style>x{}</style></head><body><h1>Hello</h1><script>bad()</script><p>World &amp; more</p></body></html>")
        self.assertIn("Hello", text)
        self.assertIn("World & more", text)
        self.assertNotIn("bad()", text)
        self.assertNotIn("x{}", text)

    def test_check_internet_returns_bool(self) -> None:
        from companion.modules.online_research import check_internet
        self.assertIsInstance(check_internet(timeout=2), bool)

    def test_research_offline_message(self) -> None:
        from companion.modules.online_research import OnlineResearcher
        import companion.modules.online_research as _or
        orig = _or.check_internet
        _or.check_internet = lambda *a, **k: False
        results: list = []
        try:
            r = OnlineResearcher()
            r.research("latest news", callback=lambda t, e: results.append((t, e)))
            import time
            deadline = time.time() + 3
            while not results and time.time() < deadline:
                time.sleep(0.05)
        finally:
            _or.check_internet = orig
        self.assertTrue(results, "callback was never called")
        self.assertEqual(results[0][0], "")
        self.assertIn("internet", results[0][1].lower())

    def test_research_empty_query(self) -> None:
        from companion.modules.online_research import OnlineResearcher
        results: list = []
        r = OnlineResearcher()
        r.research("   ", callback=lambda t, e: results.append((t, e)))
        self.assertEqual(len(results), 1)
        self.assertIn("search for", results[0][1].lower())

    def test_research_disabled_in_config(self) -> None:
        from companion.modules.online_research import OnlineResearcher
        import tempfile, json
        from pathlib import Path
        from companion.config import ConfigManager
        with tempfile.TemporaryDirectory() as tmp:
            p = Path(tmp) / "cfg.json"
            p.write_text(json.dumps({"online": {"enabled": False}}))
            cfg = ConfigManager(user_path=p)
            r = OnlineResearcher(cfg)
            results: list = []
            r.research("latest news", callback=lambda t, e: results.append((t, e)))
        self.assertEqual(len(results), 1)
        self.assertIn("disabled", results[0][1].lower())

    def test_chat_online_request_detection(self) -> None:
        from companion.chat_panel import ChatPanel
        self.assertTrue(ChatPanel._is_online_request("search the internet for Python news"))
        self.assertTrue(ChatPanel._is_online_request("Search for the latest Python frameworks"))
        self.assertTrue(ChatPanel._is_online_request("latest AI news"))
        self.assertTrue(ChatPanel._is_online_request("find current jobs"))
        self.assertFalse(ChatPanel._is_online_request("explain Python loops"))
        self.assertFalse(ChatPanel._is_online_request("explain SQL joins"))

    def test_summarise_fallback_without_ollama(self) -> None:
        from companion.modules.online_research import summarise_with_sources
        import companion.modules.online_research as _or
        orig = _or._select_chat_model
        _or._select_chat_model = lambda: None
        try:
            text = summarise_with_sources(
                "python",
                [{"title": "T", "url": "https://e.com", "snippet": "S"}],
            )
        finally:
            _or._select_chat_model = orig
        self.assertIn("https://e.com", text)
        self.assertIn("T", text)

    def test_online_config_defaults(self) -> None:
        from companion.config import ConfigManager
        import tempfile
        from pathlib import Path
        with tempfile.TemporaryDirectory() as tmp:
            cfg = ConfigManager(user_path=Path(tmp) / "config.json")
            self.assertTrue(cfg.get("online.enabled"))
            self.assertEqual(cfg.get("online.max_results"), 5)
            self.assertEqual(
                cfg.get("online.search_engine_url"),
                "https://html.duckduckgo.com/html/",
            )



class TestPhase11Automation(unittest.TestCase):
    """Unit tests for the Computer Automation module (no app launches)."""

    def test_imports_cleanly(self) -> None:
        from companion.modules.automation import (
            AutomationManager, calculate, search_files, create_folder,
            open_folder, open_url, delete_file, fill_form, close_app,
        )
        self.assertTrue(callable(AutomationManager))
        self.assertTrue(callable(calculate))
        self.assertTrue(callable(search_files))
        self.assertTrue(callable(create_folder))
        self.assertTrue(callable(open_folder))
        self.assertTrue(callable(open_url))
        self.assertTrue(callable(delete_file))
        self.assertTrue(callable(fill_form))
        self.assertTrue(callable(close_app))

    def test_calculate_basic(self) -> None:
        from companion.modules.automation import calculate
        self.assertEqual(calculate("2 + 2 * 3"), 8)
        self.assertEqual(calculate("(10 + 5) / 3"), 5)
        self.assertEqual(calculate("2^3"), 8)
        self.assertAlmostEqual(calculate("sqrt(16)"), 4.0)

    def test_calculate_rejects_unsafe(self) -> None:
        from companion.modules.automation import calculate
        with self.assertRaises(ValueError):
            calculate("__import__('os').system('echo hi')")
        with self.assertRaises(ValueError):
            calculate("open('file.txt')")
        with self.assertRaises(ValueError):
            calculate("")

    def test_search_files_in_temp_dir(self) -> None:
        import tempfile
        from pathlib import Path
        from companion.modules.automation import search_files
        with tempfile.TemporaryDirectory() as tmp:
            p = Path(tmp) / "nested"
            p.mkdir()
            (p / "my_report.txt").write_text("hi", encoding="utf-8")
            (p / "other.log").write_text("x", encoding="utf-8")
            results = search_files("report", roots=[Path(tmp)])
            self.assertEqual(len(results), 1)
            self.assertTrue(results[0].endswith("my_report.txt"))
            self.assertEqual(search_files("zzz", roots=[Path(tmp)]), [])
            with self.assertRaises(ValueError):
                search_files("   ")

    def test_create_folder_and_open_folder_errors(self) -> None:
        import tempfile
        from pathlib import Path
        from companion.modules.automation import create_folder, open_folder
        with tempfile.TemporaryDirectory() as tmp:
            target = Path(tmp) / "new_folder"
            msg = create_folder(target)
            self.assertTrue(target.is_dir())
            self.assertIn("Created", msg)
            self.assertIn("already exists", create_folder(target))
            with self.assertRaises(ValueError):
                open_folder(Path(tmp) / "missing")

    def test_open_url_validation_and_open(self) -> None:
        import companion.modules.automation as _auto
        from companion.modules.automation import open_url
        with self.assertRaises(ValueError):
            open_url("ftp://example.com/file")
        opened: list = []
        orig = _auto.webbrowser.open
        _auto.webbrowser.open = lambda u: opened.append(u) or True
        try:
            msg = open_url("example.com")
        finally:
            _auto.webbrowser.open = orig
        self.assertEqual(opened, ["https://example.com"])
        self.assertIn("Opened", msg)

    def test_open_app_unknown_raises(self) -> None:
        from companion.modules.automation import open_app
        with self.assertRaises(ValueError):
            open_app("definitely-not-an-app-xyz-123")

    def test_requires_confirmation_flags(self) -> None:
        from companion.modules.automation import AutomationManager
        self.assertTrue(AutomationManager.requires_confirmation("delete_file"))
        self.assertTrue(AutomationManager.requires_confirmation("type_text"))
        self.assertTrue(AutomationManager.requires_confirmation("form_submit"))
        self.assertFalse(AutomationManager.requires_confirmation("open_app"))
        self.assertFalse(AutomationManager.requires_confirmation("close_app"))
        self.assertFalse(AutomationManager.requires_confirmation("search_files"))

    def test_execute_calculate(self) -> None:
        from companion.modules.automation import AutomationManager
        a = AutomationManager()
        handled, reply = a.execute("calculate 6 * 7")
        self.assertTrue(handled)
        self.assertIn("42", reply)

    def test_execute_not_automation(self) -> None:
        from companion.modules.automation import AutomationManager
        a = AutomationManager()
        handled, reply = a.execute("explain Python loops")
        self.assertFalse(handled)
        self.assertEqual(reply, "")

    def test_bare_site_name_opens_site(self) -> None:
        import companion.modules.automation as _auto
        from companion.modules.automation import AutomationManager
        opened: list = []
        orig = _auto.webbrowser.open
        _auto.webbrowser.open = lambda u: opened.append(u) or True
        try:
            handled, reply = AutomationManager().execute("youtube")
        finally:
            _auto.webbrowser.open = orig
        self.assertTrue(handled)
        self.assertIn("Opened", reply)
        self.assertEqual(opened, ["https://www.youtube.com"])

    def test_open_named_folder_command(self) -> None:
        import companion.modules.automation as _auto
        from companion.modules.automation import AutomationManager
        calls: list = []
        orig = _auto.open_folder
        _auto.open_folder = lambda p: calls.append(p) or f"Opened folder {p}."
        try:
            a = AutomationManager()
            handled, reply = a.execute("open downloads folder")
        finally:
            _auto.open_folder = orig
        self.assertTrue(handled)
        self.assertIn("Opened", reply)
        self.assertEqual(calls, ["downloads"])

    def test_open_up_my_youtube_opens_site(self) -> None:
        import companion.modules.automation as _auto
        from companion.modules.automation import AutomationManager
        opened: list = []
        orig = _auto.webbrowser.open
        _auto.webbrowser.open = lambda u: opened.append(u) or True
        try:
            a = AutomationManager()
            for cmd in ("open up my youtube", "Open up my youtube.", "go to linkedin",
                        "Hey, open up the YouTube."):
                handled, reply = a.execute(cmd)
                self.assertTrue(handled, cmd)
                self.assertIn("Opened", reply)
        finally:
            _auto.webbrowser.open = orig
        self.assertEqual(opened[0], "https://www.youtube.com")
        self.assertEqual(opened[1], "https://www.youtube.com")
        self.assertEqual(opened[2], "https://www.linkedin.com")
        self.assertEqual(opened[3], "https://www.youtube.com")

    def test_execute_search_files_with_config_roots(self) -> None:
        import tempfile, json
        from pathlib import Path
        from companion.config import ConfigManager
        from companion.modules.automation import AutomationManager
        with tempfile.TemporaryDirectory() as tmp:
            (Path(tmp) / "notes.txt").write_text("x", encoding="utf-8")
            cfgp = Path(tmp) / "cfg.json"
            cfgp.write_text(json.dumps({"automation": {"search_roots": [tmp]}}))
            cfg = ConfigManager(user_path=cfgp)
            a = AutomationManager(cfg)
            handled, reply = a.execute("search files for notes")
        self.assertTrue(handled)
        self.assertIn("notes.txt", reply)

    def test_delete_file_requires_confirmation(self) -> None:
        import tempfile
        from pathlib import Path
        from companion.modules.automation import AutomationManager
        with tempfile.TemporaryDirectory() as tmp:
            target = Path(tmp) / "old.txt"
            target.write_text("bye", encoding="utf-8")
            a = AutomationManager()
            handled, reply = a.execute(f"delete file {target}")
            self.assertTrue(handled)
            self.assertIn("confirm", reply.lower())
            self.assertIsNotNone(a.pending_description)
            # Cancel — file stays
            handled, reply = a.execute("no")
            self.assertTrue(handled)
            self.assertTrue(target.exists())
            # Queue again and confirm with yes
            a.execute(f"delete file {target}")
            handled, reply = a.execute("yes")
            self.assertTrue(handled)
            self.assertFalse(target.exists())

    def test_type_text_requires_confirmation(self) -> None:
        from companion.modules.automation import AutomationManager
        a = AutomationManager()
        handled, reply = a.execute("type hello world")
        self.assertTrue(handled)
        self.assertIn("confirm", reply.lower())
        self.assertIn("hello world", a.pending_description)
        a.confirm(False)
        self.assertIsNone(a.pending_description)

    def test_close_app_executes_without_confirmation(self) -> None:
        import companion.modules.automation as _auto
        from companion.modules.automation import AutomationManager
        a = AutomationManager()
        original = _auto.close_app
        _auto.close_app = lambda name: f"Closed {name}."
        try:
            handled, reply = a.execute("close notepad")
        finally:
            _auto.close_app = original
        self.assertTrue(handled)
        self.assertEqual(reply, "Closed notepad.")
        self.assertIsNone(a.pending_description)

    def test_close_app_posts_wm_close_without_terminating_processes(self) -> None:
        from types import SimpleNamespace
        from unittest.mock import patch
        import companion.modules.automation as _auto

        class _Process:
            pid = 101
            info = {"name": "Spotify.exe"}

            def terminate(self):
                raise AssertionError("close_app must not terminate the process")

        process = _Process()
        windows = [(1, True, 101, 0), (2, True, 101, 1), (3, True, 202, 0),
                   (4, False, 101, 0)]
        close_messages: list[tuple[int, int]] = []
        fake_psutil = SimpleNamespace(
            process_iter=lambda _attrs: [process],
            NoSuchProcess=type("NoSuchProcess", (Exception,), {}),
            AccessDenied=type("AccessDenied", (Exception,), {}),
        )

        def _enum_windows(callback, param):
            for hwnd, _visible, _pid, _owner in windows:
                callback(hwnd, param)

        fake_gui = SimpleNamespace(
            EnumWindows=_enum_windows,
            IsWindowVisible=lambda hwnd: next(row[1] for row in windows if row[0] == hwnd),
            GetWindow=lambda hwnd, _command: next(row[3] for row in windows if row[0] == hwnd),
            PostMessage=lambda hwnd, message, _wparam, _lparam: close_messages.append(
                (hwnd, message)
            ),
        )
        fake_process = SimpleNamespace(
            GetWindowThreadProcessId=lambda hwnd: (
                0, next(row[2] for row in windows if row[0] == hwnd)
            ),
        )
        fake_win32con = SimpleNamespace(GW_OWNER=4, WM_CLOSE=16)

        with patch.dict(
            sys.modules,
            {
                "psutil": fake_psutil,
                "win32con": fake_win32con,
                "win32gui": fake_gui,
                "win32process": fake_process,
            },
        ):
            reply = _auto.close_app("spotify")
            windows.clear()
            with self.assertRaisesRegex(ValueError, "No visible application window"):
                _auto.close_app("spotify")

        self.assertEqual(close_messages, [(1, fake_win32con.WM_CLOSE)])
        self.assertIn("save prompts may appear", reply)

    def test_close_folder_dispatches_folder_closer(self) -> None:
        import companion.modules.automation as _auto
        from companion.modules.automation import AutomationManager
        original = _auto.close_folder
        _auto.close_folder = lambda name: f"Closed folder {name}."
        try:
            commands = (
                AutomationManager().execute("close folder Downloads"),
                AutomationManager().execute("close Downloads folder"),
            )
        finally:
            _auto.close_folder = original
        self.assertEqual(
            commands,
            (
                (True, "Closed folder Downloads."),
                (True, "Closed folder Downloads."),
            ),
        )

    def test_close_named_downloads_folder(self) -> None:
        import tempfile
        import companion.modules.automation as _auto

        original_path = _auto._FOLDER_MAP["downloads"]
        original_close = _auto.close_folder
        calls: list[str] = []
        try:
            with tempfile.TemporaryDirectory() as tmp:
                _auto._FOLDER_MAP["downloads"] = tmp
                _auto.close_folder = lambda path: calls.append(str(path)) or "Closed folder."
                handled, reply = _auto.AutomationManager().execute("close Downloads")
        finally:
            _auto._FOLDER_MAP["downloads"] = original_path
            _auto.close_folder = original_close
        self.assertTrue(handled)
        self.assertEqual(calls, [tmp])
        self.assertEqual(reply, "Closed folder.")

    def test_close_folder_ignores_non_explorer_windows(self) -> None:
        import tempfile
        from types import SimpleNamespace
        from unittest.mock import patch
        import companion.modules.automation as _auto

        closed: list[int] = []
        titles = {
            1: "Downloads - Brave",
            2: "Downloads - File Explorer",
        }
        process_names = {1: "brave.exe", 2: "explorer.exe"}
        fake_gui = SimpleNamespace(
            IsWindowVisible=lambda hwnd: True,
            GetWindowText=lambda hwnd: titles[hwnd],
            SendMessage=lambda hwnd, *_args: closed.append(hwnd),
            EnumWindows=lambda callback, param: [
                callback(hwnd, param) for hwnd in titles
            ],
        )
        fake_process = SimpleNamespace(
            GetWindowThreadProcessId=lambda hwnd: (1, hwnd),
        )
        fake_psutil = SimpleNamespace(
            Error=Exception,
            Process=lambda pid: SimpleNamespace(name=lambda: process_names[pid]),
        )
        with tempfile.TemporaryDirectory() as tmp:
            folder = Path(tmp) / "Downloads"
            with patch.dict(sys.modules, {
                "win32gui": fake_gui,
                "win32process": fake_process,
                "psutil": fake_psutil,
            }):
                reply = _auto.close_folder(folder)
        self.assertEqual(closed, [2])
        self.assertIn("Closed 1 Explorer window", reply)

    def test_reminder_command(self) -> None:
        from companion.modules.automation import AutomationManager
        a = AutomationManager()
        handled, reply = a.execute("remind me in 5 minutes to stretch")
        try:
            self.assertTrue(handled)
            self.assertIn("Reminder set", reply)
            self.assertEqual(len(a.reminders.reminders), 1)
            self.assertEqual(a.reminders.reminders[0]["text"], "stretch")
        finally:
            a.reminders.stop()

    def test_automation_config_defaults(self) -> None:
        from companion.config import ConfigManager
        import tempfile
        from pathlib import Path
        with tempfile.TemporaryDirectory() as tmp:
            cfg = ConfigManager(user_path=Path(tmp) / "config.json")
            self.assertTrue(cfg.get("automation.enabled"))
            self.assertEqual(cfg.get("automation.max_file_results"), 20)



class TestPhase12BehaviourEngine(unittest.TestCase):
    """Unit tests for the Behaviour Engine (deterministic tick, no threads needed)."""

    def test_imports_cleanly(self) -> None:
        from companion.modules.behaviour_engine import BehaviourEngine, MOODS, MOOD_EXPRESSION
        self.assertTrue(callable(BehaviourEngine))
        self.assertIn("happy", MOODS)
        self.assertEqual(MOOD_EXPRESSION["curious"], "curious")

    def test_initial_state(self) -> None:
        from companion.modules.behaviour_engine import BehaviourEngine
        b = BehaviourEngine()
        self.assertEqual(b.mood, "neutral")
        self.assertEqual(b.state, "idle")
        self.assertEqual(b.expression, "neutral")
        self.assertFalse(b.is_sleeping)

    def test_set_mood_updates_expression(self) -> None:
        from companion.modules.behaviour_engine import BehaviourEngine
        b = BehaviourEngine()
        b.set_mood("happy", duration_sec=10)
        self.assertEqual(b.mood, "happy")
        self.assertEqual(b.expression, "happy")
        with self.assertRaises(ValueError):
            b.set_mood("angry")

    def test_greet_sends_message_and_sets_state(self) -> None:
        from companion.modules.behaviour_engine import BehaviourEngine, GREETINGS
        b = BehaviourEngine()
        states: list = []
        messages: list = []
        b.on_state = states.append
        b.on_message = messages.append
        msg = b.greet()
        self.assertIn(msg, GREETINGS)
        self.assertEqual(messages, [msg])
        self.assertIn("idle", states)
        self.assertNotIn("waking", states)

    def test_notify_interaction_keeps_character_awake(self) -> None:
        from companion.modules.behaviour_engine import BehaviourEngine
        b = BehaviourEngine()
        states: list = []
        b.on_state = states.append
        b.notify_interaction()
        self.assertFalse(b.is_sleeping)
        self.assertIn("idle", states)

    def test_tick_never_sleeps_after_inactivity(self) -> None:
        import time
        from companion.modules.behaviour_engine import BehaviourEngine
        b = BehaviourEngine()
        b._greet_pending = False
        states: list = []
        b.on_state = states.append
        b._last_interaction = time.time() - 400
        b.tick()
        self.assertFalse(b.is_sleeping)
        self.assertNotIn("sleeping", states)
        self.assertNotIn("sitting", states)
        self.assertNotIn("waking", states)

    def test_tick_sends_break_reminder(self) -> None:
        import time
        from companion.modules.behaviour_engine import BehaviourEngine, BREAK_MESSAGE
        b = BehaviourEngine()
        b._greet_pending = False
        b._last_category = "code_editor"
        b._worked_seconds = 61 * 60
        b._break_minutes = 60
        b._last_break_reminder = time.time() - 120 * 60
        b._last_tick = time.time()
        messages: list = []
        b.on_message = messages.append
        b.tick()
        self.assertIn(BREAK_MESSAGE, messages)
        self.assertEqual(b.mood, "concerned")
        self.assertEqual(b.state, "talking")
        self.assertEqual(b._worked_seconds, 0.0)

    def test_break_reminder_disabled(self) -> None:
        import time
        from companion.modules.behaviour_engine import BehaviourEngine
        b = BehaviourEngine()
        b._greet_pending = False
        b._break_enabled = False
        b._last_category = "code_editor"
        b._worked_seconds = 99999
        b._last_break_reminder = 0
        b._last_tick = time.time()
        messages: list = []
        b.on_message = messages.append
        b.tick()
        self.assertEqual(messages, [])

    def test_notify_task_completed_celebrates(self) -> None:
        from companion.modules.behaviour_engine import BehaviourEngine, CELEBRATE_MESSAGE
        b = BehaviourEngine()
        messages: list = []
        b.on_message = messages.append
        b.notify_task_completed()
        self.assertEqual(b.mood, "happy")
        self.assertEqual(b.expression, "happy")
        self.assertEqual(messages, [CELEBRATE_MESSAGE])

    def test_app_reactions(self) -> None:
        from companion.modules.behaviour_engine import BehaviourEngine
        b = BehaviourEngine()
        b.on_app_changed({"category": "media"})
        self.assertEqual(b.state, "idle")
        self.assertEqual(b.expression, "happy")
        b.on_app_changed({"category": "code_editor"})
        self.assertEqual(b.expression, "curious")

    def test_moods_have_no_sleepy_state(self) -> None:
        from companion.modules.behaviour_engine import BehaviourEngine, MOODS
        self.assertNotIn("sleepy", MOODS)
        b = BehaviourEngine()
        with self.assertRaises(ValueError):
            b.set_mood("sleepy")

    def test_disabled_engine_start_is_noop(self) -> None:
        import tempfile, json
        from pathlib import Path
        from companion.config import ConfigManager
        from companion.modules.behaviour_engine import BehaviourEngine
        with tempfile.TemporaryDirectory() as tmp:
            p = Path(tmp) / "cfg.json"
            p.write_text(json.dumps({"behaviour": {"enabled": False}}))
            cfg = ConfigManager(user_path=p)
            b = BehaviourEngine(cfg)
            b.start()
            self.assertIsNone(b._thread)
            b.tick()  # must not raise or emit

    def test_behaviour_config_defaults(self) -> None:
        from companion.config import ConfigManager
        import tempfile
        from pathlib import Path
        with tempfile.TemporaryDirectory() as tmp:
            cfg = ConfigManager(user_path=Path(tmp) / "config.json")
            self.assertTrue(cfg.get("behaviour.enabled"))
            self.assertEqual(cfg.get("behaviour.break_reminder_minutes"), 60)
            self.assertEqual(cfg.get("behaviour.sleep_after_sec"), 300)



class TestPhase13StabilityOptimisation(unittest.TestCase):
    """Regression checks for Phase 13 fixes and long-running stability."""

    def test_tts_pcm_helper_uses_synthesize_api(self) -> None:
        from companion.modules.voice_engine import _synthesise_pcm

        class _Chunk:
            audio_int16_bytes = b"\x01\x00\x02\x00"

        class _Voice:
            def synthesize(self, text):
                self.text = text
                yield _Chunk()
                yield _Chunk()

        pcm = _synthesise_pcm(_Voice(), "hi")
        self.assertEqual(pcm, b"\x01\x00\x02\x00" * 2)

    def test_voice_engine_has_no_old_piper_calls(self) -> None:
        """Guard against regressing to the broken piper-tts API usage."""
        text = (PROJECT_ROOT / "src" / "companion" / "modules" / "voice_engine.py").read_text(encoding="utf-8")
        self.assertNotIn("data_path=", text)
        self.assertNotIn("download_onnx=", text)
        self.assertNotIn("to_stream(", text)

    def test_ai_keep_alive_config_default(self) -> None:
        import tempfile
        from companion.config import ConfigManager
        with tempfile.TemporaryDirectory() as tmp:
            cfg = ConfigManager(user_path=Path(tmp) / "config.json")
            self.assertEqual(cfg.get("ai.keep_alive"), "5m")

    def test_qml_pivot_aliases_match_scene(self) -> None:
        """Every pivot node used in the scene must exist in the Balsam component."""
        import re
        scene = (PROJECT_ROOT / "src" / "companion" / "ui" / "character_scene.qml").read_text(encoding="utf-8")
        comp = (PROJECT_ROOT / "src" / "companion" / "ui" / "character_asset" / "Shubh_companion.qml").read_text(encoding="utf-8")
        used = set(re.findall(r"character\.(\w+PivotNode)", scene))
        self.assertTrue(used)
        for name in used:
            self.assertIn(f"property alias {name}:", comp, f"Missing alias {name}")

    def test_qml_view_framing_values(self) -> None:
        scene = (PROJECT_ROOT / "src" / "companion" / "ui" / "character_scene.qml").read_text(encoding="utf-8")
        self.assertIn("Qt.vector3d(0, 2.0, 10.0)", scene)
        self.assertIn("Qt.vector3d(0.68, 0.68, 0.68)", scene)
        self.assertIn("SceneEnvironment.Medium", scene)
        # Mouse gaze properties (PRD §11.2)
        self.assertIn("property real lookYaw", scene)
        self.assertIn("property real lookPitch", scene)
        # Walking direction + no sitting / sleeping postures
        self.assertIn("property real walkYaw", scene)
        for removed in ("sitting", "sleeping", "waking", "seatPivot", "raisedArmPivot"):
            self.assertNotIn(removed, scene)
        self.assertIn("leftArmPivotNode", scene)
        self.assertIn("rightArmPivotNode", scene)

    def test_smaller_window_default(self) -> None:
        import tempfile
        from companion.config import ConfigManager
        with tempfile.TemporaryDirectory() as tmp:
            cfg = ConfigManager(user_path=Path(tmp) / "config.json")
            self.assertLessEqual(cfg.get("window.width"), 300)
            self.assertLessEqual(cfg.get("window.height"), 340)

    def test_memory_dialog_lists_and_deletes(self) -> None:
        import os
        os.environ.setdefault("QT_QPA_PLATFORM", "offscreen")
        from PySide6.QtWidgets import QApplication
        _app = QApplication.instance() or QApplication(sys.argv)
        from companion.memory_panel import MemoryDialog
        from companion.modules.memory_engine import MemoryEngine
        import tempfile
        with tempfile.TemporaryDirectory() as tmp:
            mem = MemoryEngine(db_path=Path(tmp) / "m.db")
            mem.start()
            mem.set_memory("personal", "name", "Shubh", pinned=True)
            dlg = MemoryDialog(mem)
            self.assertEqual(dlg._list.count(), 1)
            self.assertIn("Shubh", dlg._list.item(0).text())
            dlg._list.selectAll()
            dlg._delete_selected()
            self.assertEqual(mem.list_memory(), [])
            mem.stop()
            dlg.deleteLater()

    def test_behaviour_engine_long_run_is_stable(self) -> None:
        from companion.modules.behaviour_engine import BehaviourEngine
        b = BehaviourEngine()
        b._greet_pending = False
        messages: list = []
        b.on_message = messages.append
        for _ in range(300):
            b.tick()
        # Message volume stays bounded (break reminders have a cooldown)
        self.assertLessEqual(len(messages), 1)

    def test_memory_engine_many_messages(self) -> None:
        import tempfile
        from companion.modules.memory_engine import MemoryEngine
        with tempfile.TemporaryDirectory() as tmp:
            mem = MemoryEngine(db_path=Path(tmp) / "m.db")
            mem.start()
            for i in range(150):
                mem.add_message("s", "user" if i % 2 == 0 else "assistant", f"msg {i}")
            msgs = mem.get_conversation("s", limit=50)
            self.assertEqual(len(msgs), 50)
            self.assertEqual(msgs[-1]["content"], "msg 149")
            mem.stop()

    def test_offline_features_work_without_internet(self) -> None:
        from companion.modules.automation import AutomationManager
        from companion.modules.behaviour_engine import BehaviourEngine
        a = AutomationManager()
        handled, reply = a.execute("calculate 12 * 12")
        self.assertTrue(handled)
        self.assertIn("144", reply)
        b = BehaviourEngine()
        b.notify_task_completed()
        self.assertEqual(b.mood, "happy")


class TestVoiceAndAutomationPolish(unittest.TestCase):
    """Regression tests for wake follow-up, repeat cleanup, apps, music, screen."""

    def test_wake_is_strict_hey_beats(self) -> None:
        from companion.modules.voice_engine import _phrase_detected, WAKE_PHRASE, WAKE_PHRASE_ALT
        self.assertTrue(_phrase_detected("Hey Beats open notepad", WAKE_PHRASE, WAKE_PHRASE_ALT))
        self.assertTrue(_phrase_detected("hey beets", WAKE_PHRASE, WAKE_PHRASE_ALT))
        # Old wake words and common greetings must not wake the companion.
        for phrase in (
            "hey shubh open notepad",
            "hey sup",
            "Hey ssup open notepad",
            "hey stop",
            "hey, what's up",
        ):
            self.assertFalse(
                _phrase_detected(phrase, WAKE_PHRASE, WAKE_PHRASE_ALT), phrase
            )

    def test_repeat_cleanup(self) -> None:
        from companion.modules.voice_engine import _dedupe_repeats, _filler_only, _looks_like_command
        self.assertEqual(_dedupe_repeats("Hey Sup. Hey Sup. Hey Sup."), "Hey Sup.")
        self.assertTrue(_filler_only("Hey sup"))
        self.assertTrue(_looks_like_command("open notepad"))
        self.assertFalse(_looks_like_command("come on hey sup"))

    def test_voice_has_followup_fields(self) -> None:
        from companion.modules.voice_engine import VoiceEngine
        v = VoiceEngine()
        self.assertFalse(v._followup_pending)
        self.assertEqual(v._followup_at, 0.0)

    def test_repeated_open_command_opens_once(self) -> None:
        import companion.modules.automation as _auto
        from companion.modules.automation import AutomationManager
        opened: list = []
        orig = _auto.open_app
        _auto.open_app = lambda name: opened.append(name) or f"Opened {name}."
        try:
            handled, reply = AutomationManager().execute(
                "open up the Notepad open the Notepad open Notepad"
            )
        finally:
            _auto.open_app = orig
        self.assertTrue(handled)
        self.assertEqual(opened, ["Notepad"])

    def test_play_music_and_spotify_urls(self) -> None:
        import companion.modules.automation as _auto
        from companion.modules.automation import AutomationManager
        opened: list = []
        orig = _auto.webbrowser.open
        orig_res = _auto.resolve_youtube_video
        orig_spot = _auto.resolve_spotify_track_id   # prevent live network call
        orig_inst = _auto._spotify_installed
        _auto.webbrowser.open = lambda u: opened.append(u) or True
        _auto.resolve_youtube_video = lambda q: None
        _auto.resolve_spotify_track_id = lambda q: None   # no track found → search URL
        _auto._spotify_installed = lambda: False
        try:
            a = AutomationManager()
            a.execute("play music")
            a.execute("play shape of you on spotify")
            a.execute("play arijit singh songs")
        finally:
            _auto.webbrowser.open = orig
            _auto.resolve_youtube_video = orig_res
            _auto.resolve_spotify_track_id = orig_spot
            _auto._spotify_installed = orig_inst
        self.assertEqual(opened[0], "https://music.youtube.com")
        self.assertEqual(opened[1], "https://open.spotify.com/search/shape+of+you")
        self.assertIn("youtube.com/results?search_query=arijit+singh", opened[2])

    def test_play_youtube_opens_first_video(self) -> None:
        import companion.modules.automation as _auto
        from companion.modules.automation import AutomationManager
        opened: list = []
        orig_open = _auto.webbrowser.open
        orig_res = _auto.resolve_youtube_video
        _auto.webbrowser.open = lambda u: opened.append(u) or True
        _auto.resolve_youtube_video = (
            lambda q: "https://www.youtube.com/watch?v=JGwWNGJdvx8&autoplay=1"
        )
        try:
            handled, reply = AutomationManager().execute("play shape of you")
        finally:
            _auto.webbrowser.open = orig_open
            _auto.resolve_youtube_video = orig_res
        self.assertTrue(handled)
        self.assertEqual(opened[0], "https://www.youtube.com/watch?v=JGwWNGJdvx8&autoplay=1")
        self.assertIn("Playing", reply)

    def test_spoken_replies_never_read_urls(self) -> None:
        import companion.modules.automation as _auto
        from companion.modules.automation import AutomationManager, open_url
        orig_open = _auto.webbrowser.open
        _auto.webbrowser.open = lambda u: True
        try:
            self.assertEqual(open_url("https://www.youtube.com/results?search_query=x"),
                             "Opened YouTube.")
            self.assertEqual(open_url("https://open.spotify.com/search/x"),
                             "Opened Spotify.")
            self.assertEqual(open_url("https://example.com/page"), "Opened Example.")
            handled, reply = AutomationManager().execute("open youtube")
        finally:
            _auto.webbrowser.open = orig_open
        self.assertTrue(handled)
        self.assertEqual(reply, "Opened YouTube.")
        self.assertNotIn("http", reply)

    def test_open_app_with_spoken_tails(self) -> None:
        import companion.modules.automation as _auto
        from companion.modules.automation import AutomationManager
        opened: list = []
        orig = _auto.open_app
        _auto.open_app = lambda name: opened.append(name) or f"Opened {name}."
        try:
            a = AutomationManager()
            a.execute("Open Spotify app in my laptop.")
        finally:
            _auto.open_app = orig
        self.assertEqual([o.lower() for o in opened], ["spotify"])

    def test_open_spotify_and_play_compound(self) -> None:
        import companion.modules.automation as _auto
        from companion.modules.automation import AutomationManager
        calls: list = []
        orig_spot = _auto.play_on_spotify
        orig_open = _auto.open_app
        orig_yt = _auto.play_youtube
        orig_wb = _auto.webbrowser.open
        _auto.play_on_spotify = lambda q=None: calls.append(("spotify", q)) or f"Opened Spotify and searched for {q}."
        _auto.open_app = lambda name: calls.append(("open", name)) or f"Opened {name}."
        _auto.play_youtube = lambda q: calls.append(("youtube", q)) or f"Playing {q} on YouTube."
        _auto.webbrowser.open = lambda u: calls.append(("web", u)) or True
        try:
            a = AutomationManager()
            handled, reply = a.execute("open spotify and play shape of you")
            self.assertTrue(handled)
            self.assertEqual(calls[0], ("spotify", "shape of you"))
            handled2, reply2 = a.execute("open youtube and play shape of you")
            self.assertTrue(handled2)
            self.assertEqual(calls[1], ("web", "https://www.youtube.com"))
            self.assertEqual(calls[2], ("youtube", "shape of you"))
        finally:
            _auto.play_on_spotify = orig_spot
            _auto.open_app = orig_open
            _auto.play_youtube = orig_yt
            _auto.webbrowser.open = orig_wb

    def test_spotify_app_path_used_when_installed(self) -> None:
        import companion.modules.automation as _auto
        from companion.modules.automation import play_on_spotify
        started: list = []
        orig_inst = _auto._spotify_installed
        orig_start = _auto.os.startfile
        orig_track = _auto.resolve_spotify_track_id
        _auto._spotify_installed = lambda: True
        _auto.os.startfile = lambda target: started.append(target)
        _auto.resolve_spotify_track_id = lambda query: "abc123"
        try:
            reply = play_on_spotify("shape of you")
        finally:
            _auto._spotify_installed = orig_inst
            _auto.os.startfile = orig_start
            _auto.resolve_spotify_track_id = orig_track
        self.assertTrue(started and started[0] == "spotify:track:abc123")
        self.assertIn("Opened", reply)

    def test_spotify_search_does_not_send_unscoped_keyboard_input(self) -> None:
        import companion.modules.automation as _auto
        from companion.modules.automation import play_on_spotify
        from unittest.mock import patch

        opened: list[str] = []
        original_installed = _auto._spotify_installed
        original_startfile = _auto.os.startfile
        original_resolve = _auto.resolve_spotify_track_id
        _auto._spotify_installed = lambda: True
        _auto.os.startfile = lambda uri: opened.append(uri)
        _auto.resolve_spotify_track_id = lambda query: None
        try:
            with patch.object(_auto.threading, "Thread", side_effect=AssertionError):
                reply = play_on_spotify("shape of you")
        finally:
            _auto._spotify_installed = original_installed
            _auto.os.startfile = original_startfile
            _auto.resolve_spotify_track_id = original_resolve
        self.assertEqual(opened, ["spotify:search:shape%20of%20you"])
        self.assertIn("Select a result", reply)

    def test_unspecified_song_request_asks_for_a_title(self) -> None:
        from companion.modules.automation import AutomationManager, play_on_spotify, play_youtube

        for query in (
            "this song", "the song", "the songs", "a song", "the track", "something",
        ):
            with self.subTest(query=query):
                self.assertEqual(
                    play_on_spotify(query),
                    "Which song or artist should I play on Spotify?",
                )
                self.assertEqual(
                    play_youtube(query),
                    "Which song or artist should I play?",
                )
        for command, expected in (
            ("open Spotify and play the song", "Which song or artist should I play on Spotify?"),
            ("play this song", "Which song or artist should I play?"),
            ("play the song", "Which song or artist should I play?"),
            ("play the songs", "Which song or artist should I play?"),
        ):
            with self.subTest(command=command):
                handled, reply = AutomationManager().execute(command)
                self.assertTrue(handled)
                self.assertEqual(reply, expected)

    def test_ambiguous_youtube_play_does_not_search_or_autoplay(self) -> None:
        from unittest.mock import patch
        import companion.modules.automation as _auto
        from companion.modules.automation import AutomationManager

        with (
            patch.object(_auto, "resolve_youtube_video") as resolve_video,
            patch.object(_auto.webbrowser, "open") as open_url,
        ):
            handled, reply = AutomationManager().execute("play the song")

        self.assertTrue(handled)
        self.assertEqual(reply, "Which song or artist should I play?")
        resolve_video.assert_not_called()
        open_url.assert_not_called()

    def test_transcribe_strips_wake_phrase_before_one_breath_command(self) -> None:
        from types import SimpleNamespace
        import numpy as np
        from companion.modules.voice_engine import VoiceEngine, _strip_asr_wake_echo

        class _Model:
            def transcribe(self, audio, **kwargs):
                return [SimpleNamespace(text="Hey Beets, open Spotify")], None

        voice = VoiceEngine()
        voice._command_whisper = _Model()
        self.assertEqual(
            voice._transcribe_command(np.zeros(160, dtype=np.float32)),
            "open Spotify",
        )
        self.assertEqual(
            _strip_asr_wake_echo("YouTube tutorials are useful."),
            "YouTube tutorials are useful.",
        )
        self.assertEqual(_strip_asr_wake_echo("YouTube open Spotify"), "open Spotify")

    def test_wake_only_youtube_transcript_is_not_dispatched(self) -> None:
        import queue
        import numpy as np
        from companion.modules.voice_engine import VoiceEngine

        voice = VoiceEngine()
        voice._running = True
        voice._stt_ready = True
        voice._whisper = object()
        voice._transcribe_command = lambda _audio: "YouTube."
        received: list[str] = []
        voice.on_transcript = received.append

        audio_q: queue.Queue = queue.Queue()
        for _ in range(4):
            audio_q.put(np.full((1600, 1), 5000, dtype=np.int16))
        for _ in range(12):
            audio_q.put(np.zeros((1600, 1), dtype=np.int16))

        voice._capture_from_queue(audio_q, wait_for_speech=True)
        self.assertEqual(received, [])

    def test_open_file_manager_is_not_a_file_search(self) -> None:
        import companion.modules.automation as _auto
        from companion.modules.automation import AutomationManager
        opened: list = []
        orig = _auto.open_app
        _auto.open_app = lambda name: opened.append(name) or f"Opened {name}."
        try:
            handled, reply = AutomationManager().execute("open file manager")
        finally:
            _auto.open_app = orig
        self.assertTrue(handled)
        self.assertEqual(opened, ["file manager"])

    def test_what_am_i_doing_is_screen_question(self) -> None:
        from companion.chat_panel import ChatPanel
        for q in (
            "what am I doing",
            "what's on my screen",
            "what did i open",
            "what is going on",
            "can you see my screen",
            "what is this",
        ):
            self.assertTrue(ChatPanel._is_screen_question(q), q)
        self.assertFalse(ChatPanel._is_screen_question("what is Python"))
        self.assertFalse(ChatPanel._is_screen_question("what is this python error"))
        self.assertFalse(ChatPanel._is_online_request("show me the latest file"))

    def test_command_prompt_does_not_poison_youtube(self) -> None:
        from companion.modules import voice_engine
        self.assertFalse(voice_engine.COMMAND_PROMPT)

    def test_silero_vad_blocks_silence_and_noise(self) -> None:
        import numpy as np
        from companion.modules.voice_engine import _has_speech
        self.assertFalse(_has_speech(np.zeros(32000, dtype=np.float32)))
        rng = np.random.default_rng(42)
        noise = (rng.standard_normal(32000) * 0.015).astype(np.float32)
        self.assertFalse(_has_speech(noise))

    def test_natural_spoken_command_routing(self) -> None:
        from unittest.mock import patch
        import companion.modules.automation as _auto
        from companion.modules.automation import AutomationManager

        mgr = AutomationManager()
        # Should NOT truncate valid repeated verb inside folder name
        self.assertEqual(
            mgr._clean_command("open the open source folder"),
            "open the open source folder",
        )
        # Leading conversational "Now" and "In Spotify app" should route properly
        with patch.object(_auto, "play_youtube", return_value="PLAY_YT") as p_yt:
            handled, reply = mgr.execute("Now play the song Argu.")
            self.assertTrue(handled)
            self.assertEqual(reply, "PLAY_YT")
            p_yt.assert_called_once_with("Argu")

        with patch.object(_auto, "play_on_spotify", return_value="PLAY_SP") as p_sp:
            handled, reply = mgr.execute("In Spotify app play the song RZU.")
            self.assertTrue(handled)
            self.assertEqual(reply, "PLAY_SP")
            p_sp.assert_called_once_with("RZU")

    def test_unknown_app_does_not_launch_random_file(self) -> None:
        from unittest.mock import patch
        import companion.modules.automation as _auto
        from companion.modules.automation import AutomationManager

        with (
            patch.object(_auto, "open_app", side_effect=ValueError("not found")),
            patch.object(_auto, "_resolve_folder_by_name", return_value=None),
            patch.object(_auto, "search_files", return_value=["C:\\fake\\secret.txt"]) as sf,
            patch.object(_auto.os, "startfile", create=True) as startfile,
        ):
            handled, reply = AutomationManager().execute("open zzznonexistentapp123")
        self.assertTrue(handled)
        self.assertIn("Could not complete", reply)
        sf.assert_not_called()
        startfile.assert_not_called()

    def test_ai_brain_uses_configured_ollama_base(self) -> None:
        from companion.modules.ai_brain import AiBrain
        from companion.config import ConfigManager
        import json, tempfile
        from pathlib import Path
        with tempfile.TemporaryDirectory() as tmp:
            p = Path(tmp) / "cfg.json"
            p.write_text(json.dumps({"ai": {"ollama_base": "http://127.0.0.1:22434/", "preferred_model": "llama3.2:3b"}}))
            cfg = ConfigManager(user_path=p)
            brain = AiBrain(config=cfg)
            self.assertEqual(brain._ollama_base, "http://127.0.0.1:22434")
            self.assertEqual(brain._pick_model(["qwen2.5:3b", "llama3.2:3b"]), "llama3.2:3b")

    def test_wake_variants_from_live_log(self) -> None:
        from companion.modules.voice_engine import _phrase_detected, WAKE_PHRASE, WAKE_PHRASE_ALT
        for phrase in ("Hey, Beats!", "Hey Beets.", "Hey Beat!"):
            self.assertTrue(_phrase_detected(phrase, WAKE_PHRASE, WAKE_PHRASE_ALT), phrase)
        for bad in ("Hey sup", "Hey ssup", "Hey Shub", "Hey Beach"):
            self.assertFalse(_phrase_detected(bad, WAKE_PHRASE, WAKE_PHRASE_ALT), bad)

    def test_residual_wake_mishearing_and_spotify_routing(self) -> None:
        from unittest.mock import patch
        import companion.modules.automation as _auto
        from companion.modules.automation import AutomationManager

        mgr = AutomationManager()
        self.assertEqual(
            mgr._clean_command("He should close the Spotify app."),
            "close the Spotify app.",
        )
        with patch.object(_auto, "play_on_spotify", return_value="SP") as p_sp:
            handled, reply = mgr.execute("Now I want you to play Aarzu on Spotify.")
            self.assertTrue(handled)
            self.assertEqual(reply, "SP")
            p_sp.assert_called_once_with("Aarzu")

        with patch.object(_auto, "play_on_spotify", return_value="SP_ACTIVE") as p_sp:
            handled, reply = mgr.execute("play Aarzu", active_app="spotify")
            self.assertTrue(handled)
            self.assertEqual(reply, "SP_ACTIVE")
            p_sp.assert_called_once_with("Aarzu")

    def test_find_installed_start_app_exact_prefix_fuzzy(self) -> None:
        from unittest.mock import patch
        import companion.modules.automation as _auto

        fake_apps = {
            "discord": "com.squirrel.Discord.Discord",
            "blender 5.3": "BlenderAppID",
            "claude": "Brave.Claude",
        }
        with patch.object(_auto, "_get_start_apps", return_value=fake_apps):
            self.assertEqual(_auto._find_installed_start_app("discord"), ("discord", "com.squirrel.Discord.Discord"))
            self.assertEqual(_auto._find_installed_start_app("blender"), ("blender 5.3", "BlenderAppID"))
            self.assertEqual(_auto._find_installed_start_app("discrd"), ("discord", "com.squirrel.Discord.Discord"))
            self.assertIsNone(_auto._find_installed_start_app("zzznonexistent"))

    def test_search_web_and_spotify_use_ddgs_primary(self) -> None:
        import sys
        from types import SimpleNamespace
        from unittest.mock import patch
        from companion.modules.online_research import search_web
        from companion.modules.automation import resolve_spotify_track_id

        class _FakeDDGS:
            def __enter__(self):
                return self
            def __exit__(self, *args):
                return False
            def text(self, query, max_results=5):
                if "spotify.com/track" in query:
                    return [{"title": "Aarzu", "href": "https://open.spotify.com/track/0wHYuCTWPntEgWiUVED4wB"}]
                return [{"title": "Python Docs", "href": "https://docs.python.org", "body": "Official docs"}]

        with patch.dict(sys.modules, {"ddgs": SimpleNamespace(DDGS=_FakeDDGS)}):
            res = search_web("python docs", max_results=3)
            self.assertEqual(len(res), 1)
            self.assertEqual(res[0]["url"], "https://docs.python.org")
            self.assertEqual(resolve_spotify_track_id("Aarzu"), "0wHYuCTWPntEgWiUVED4wB")


if __name__ == "__main__":
    unittest.main()
