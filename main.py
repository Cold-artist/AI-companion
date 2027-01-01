"""Application entry point for Personal AI Desktop Companion."""

from __future__ import annotations

import argparse
import os
import sys
from pathlib import Path

# Under pythonw.exe (e.g. Windows auto-start), stdout/stderr are None.
# Redirecting them to devnull prevents tqdm / HuggingFace / StreamHandler crashes.
if sys.stdout is None:
    sys.stdout = open(os.devnull, "w", encoding="utf-8")
if sys.stderr is None:
    sys.stderr = open(os.devnull, "w", encoding="utf-8")

PROJECT_ROOT = Path(__file__).resolve().parent
SRC_DIR = PROJECT_ROOT / "src"
if str(SRC_DIR) not in sys.path:
    sys.path.insert(0, str(SRC_DIR))

from companion import APP_NAME, APP_VERSION  # noqa: E402
from companion.app import run_gui  # noqa: E402
from companion.config import ConfigManager  # noqa: E402
from companion.errors import install_exception_hook  # noqa: E402
from companion.logging_setup import setup_logging  # noqa: E402


def parse_args(argv: list[str] | None = None) -> argparse.Namespace:
    parser = argparse.ArgumentParser(description=APP_NAME)
    parser.add_argument(
        "--smoke-test",
        action="store_true",
        help="Open the window briefly and close automatically for startup verification.",
    )
    parser.add_argument(
        "--no-gui",
        action="store_true",
        help="Initialize config and logging only without starting Qt.",
    )
    return parser.parse_args(argv)


def main(argv: list[str] | None = None) -> int:
    args = parse_args(argv)
    config = ConfigManager()
    log_path = config.resolve_path(config.get("logging.file", "logs/companion.log"))
    logger = setup_logging(
        log_file=log_path,
        level=str(config.get("logging.level", "INFO")),
        max_bytes=int(config.get("logging.max_bytes", 2_097_152)),
        backup_count=int(config.get("logging.backup_count", 3)),
    )
    install_exception_hook(logger)

    logger.info("Starting %s v%s", APP_NAME, APP_VERSION)
    for warning in config.warnings:
        logger.warning(warning)

    if args.no_gui:
        logger.info("Headless startup check completed cleanly (--no-gui).")
        return 0

    auto_close_ms = 800 if args.smoke_test else None
    exit_code = run_gui(config, logger, auto_close_ms=auto_close_ms)
    logger.info("Exiting %s with code %d", APP_NAME, exit_code)
    return exit_code


if __name__ == "__main__":
    raise SystemExit(main())
