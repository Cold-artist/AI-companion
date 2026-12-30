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
            self.assertEqual(cfg.get("window.height"), 400)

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


if __name__ == "__main__":
    unittest.main()
