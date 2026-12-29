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
            self.assertEqual(cfg.get("window.height"), 380)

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


if __name__ == "__main__":
    unittest.main()
