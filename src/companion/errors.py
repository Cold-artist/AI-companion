"""Top-level error handling and safe exception reporting."""

from __future__ import annotations

import logging
import sys
import traceback
from collections.abc import Callable
from types import TracebackType

ErrorCallback = Callable[[str, BaseException], None]


def format_exception(exc_type: type[BaseException], exc_value: BaseException, exc_tb: TracebackType | None) -> str:
    """Format an exception traceback into a readable string."""
    return "".join(traceback.format_exception(exc_type, exc_value, exc_tb))


def install_exception_hook(
    logger: logging.Logger,
    on_error: ErrorCallback | None = None,
) -> None:
    """Install sys.excepthook so unhandled errors are logged cleanly."""

    def _hook(
        exc_type: type[BaseException],
        exc_value: BaseException,
        exc_tb: TracebackType | None,
    ) -> None:
        if issubclass(exc_type, KeyboardInterrupt):
            sys.__excepthook__(exc_type, exc_value, exc_tb)
            return

        details = format_exception(exc_type, exc_value, exc_tb)
        logger.critical("Unhandled exception:\n%s", details)

        if on_error is not None:
            try:
                on_error(str(exc_value) or exc_type.__name__, exc_value)
            except Exception:
                logger.exception("Error callback failed while reporting unhandled exception.")

    sys.excepthook = _hook
