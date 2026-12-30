"""Minimal PySide6 desktop foundation window (Phase 1)."""

from __future__ import annotations

import logging
import sys
from pathlib import Path

from companion import APP_NAME, APP_VERSION
from companion.character_view import MODEL_PATH, create_character_view
from companion.config import ConfigManager
from companion.errors import install_exception_hook


def run_gui(
    config: ConfigManager,
    logger: logging.Logger,
    *,
    auto_close_ms: int | None = None,
) -> int:
    """Launch the Phase 1 foundation window and return the Qt exit code."""
    try:
        from PySide6.QtCore import Qt, QTimer
        from PySide6.QtGui import QCloseEvent, QFont
        from PySide6.QtWidgets import (
            QApplication,
            QComboBox,
            QFrame,
            QLabel,
            QMainWindow,
            QMessageBox,
            QPushButton,
            QVBoxLayout,
            QWidget,
        )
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
    app.setApplicationName(str(config.get("app.name", APP_NAME)))
    app.setApplicationVersion(str(config.get("app.version", APP_VERSION)))

    class FoundationWindow(QMainWindow):
        def __init__(self) -> None:
            super().__init__()
            app_name = str(config.get("app.name", APP_NAME))
            app_version = str(config.get("app.version", APP_VERSION))
            self.setWindowTitle(f"{app_name} v{app_version} — Foundation")
            width = int(config.get("window.width", 520))
            height = int(config.get("window.height", 380))
            self.resize(width, height)

            saved_x = config.get("window.x")
            saved_y = config.get("window.y")
            if config.get("window.remember_position", True) and saved_x is not None and saved_y is not None:
                self.move(int(saved_x), int(saved_y))

            central = QWidget()
            layout = QVBoxLayout(central)
            layout.setContentsMargins(24, 24, 24, 24)
            layout.setSpacing(14)

            title = QLabel(app_name)
            title_font = QFont()
            title_font.setPointSize(16)
            title_font.setBold(True)
            title.setFont(title_font)
            layout.addWidget(title)

            subtitle = QLabel(f"Version {app_version}  •  Phase 3: Character Animations")
            subtitle.setStyleSheet("color: #666666;")
            layout.addWidget(subtitle)

            divider = QFrame()
            divider.setFrameShape(QFrame.Shape.HLine)
            divider.setFrameShadow(QFrame.Shadow.Sunken)
            layout.addWidget(divider)

            character_view = create_character_view()
            character_view.setMinimumHeight(250)
            layout.addWidget(character_view, stretch=1)
            if not MODEL_PATH.is_file():
                logger.warning("3D character model is missing: %s", MODEL_PATH)
            character_view.statusChanged.connect(
                lambda: logger.info("Qt Quick 3D scene status: %s", character_view.status().name)
            )
            animation_controls = QWidget()
            animation_layout = QVBoxLayout(animation_controls)
            animation_layout.setContentsMargins(0, 0, 0, 0)
            animation_label = QLabel("Character state")
            animation_selector = QComboBox()
            animation_selector.addItems(
                ["Idle", "Walking", "Sitting", "Sleeping", "Waking", "Listening", "Talking"]
            )
            animation_selector.currentTextChanged.connect(
                lambda state: character_view.rootObject().setProperty("animationState", state.lower())
                if character_view.rootObject() is not None
                else None
            )
            animation_layout.addWidget(animation_label)
            animation_layout.addWidget(animation_selector)
            expression_label = QLabel("Facial expression")
            expression_selector = QComboBox()
            expression_selector.addItems(["Neutral", "Happy", "Concerned", "Curious", "Sleepy"])
            expression_selector.currentTextChanged.connect(
                lambda expression: character_view.rootObject().setProperty("expressionState", expression.lower())
                if character_view.rootObject() is not None
                else None
            )
            animation_layout.addWidget(expression_label)
            animation_layout.addWidget(expression_selector)
            layout.addWidget(animation_controls)

            ref_rel = config.get("character.reference_image", "")
            ref_path = config.resolve_path(ref_rel) if ref_rel else Path("")
            ref_status = "Found" if ref_rel and ref_path.is_file() else "Missing"
            offline_mode = "Enabled" if config.get("app.offline_first", True) else "Disabled"
            screen_awareness = (
                "Enabled" if config.get("privacy.screen_awareness_enabled", False) else "Off (default)"
            )
            log_path = config.resolve_path(config.get("logging.file", "logs/companion.log"))

            info_lines = [
                f"<b>Mode:</b> Offline-first ({offline_mode})",
                f"<b>Character Reference:</b> {ref_status} ({ref_rel or 'not configured'})",
                f"<b>Screen Awareness:</b> {screen_awareness}",
                f"<b>User Config:</b> {config.user_path}",
                f"<b>Log File:</b> {log_path}",
                "<b>Status:</b> Local 3D character preview with idle and walking states; later systems remain in later phases.",
            ]
            if config.warnings:
                info_lines.append(
                    f"<b>Config Warnings:</b> {'; '.join(config.warnings)}"
                )

            details = QLabel("<br>".join(info_lines))
            details.setWordWrap(True)
            details.setTextFormat(Qt.TextFormat.RichText)
            layout.addWidget(details)

            layout.addStretch(1)

            close_btn = QPushButton("Exit Cleanly")
            close_btn.clicked.connect(self.close)
            layout.addWidget(close_btn, alignment=Qt.AlignmentFlag.AlignRight)

            self.setCentralWidget(central)

        def closeEvent(self, event: QCloseEvent) -> None:
            if auto_close_ms is None:
                if config.get("window.remember_position", True):
                    pos = self.pos()
                    config.set("window.x", pos.x())
                    config.set("window.y", pos.y())
                try:
                    config.save()
                    logger.info("Configuration saved to %s", config.user_path)
                except OSError as exc:
                    logger.warning("Failed to save configuration on close: %s", exc)
            else:
                logger.info("Smoke-test mode: skipped saving window position.")
            logger.info("Application window closed cleanly.")
            event.accept()

    window = FoundationWindow()

    def show_error_dialog(message: str, _exc: BaseException) -> None:
        if QApplication.instance() is not None and auto_close_ms is None:
            QMessageBox.critical(window, "Unexpected Error", f"An error occurred:\n{message}")

    install_exception_hook(logger, on_error=show_error_dialog if auto_close_ms is None else None)
    window.show()
    logger.info("Foundation GUI started (%dx%d).", window.width(), window.height())

    if auto_close_ms is not None:
        logger.info("Smoke-test timer armed: closing in %d ms.", auto_close_ms)
        QTimer.singleShot(auto_close_ms, window.close)

    return int(app.exec())
