"""Qt Quick 3D widget for the local Blender-exported character asset."""

from __future__ import annotations

from pathlib import Path

from PySide6.QtCore import QPoint, Qt, QUrl
from PySide6.QtGui import QMouseEvent
from PySide6.QtQuickWidgets import QQuickWidget
from PySide6.QtQml import QQmlContext

from companion.config import PROJECT_ROOT

SCENE_PATH = Path(__file__).resolve().parent / "ui" / "character_scene.qml"
MODEL_PATH = PROJECT_ROOT / "assets" / "character" / "shubh_companion.glb"


class DraggableCharacterView(QQuickWidget):
    """Let users drag the character preview's host window from the 3D view."""

    def __init__(self) -> None:
        super().__init__()
        self._drag_offset: QPoint | None = None
        # True while the user drags the character; app pauses wandering then.
        self.dragging = False

    def mousePressEvent(self, event: QMouseEvent) -> None:
        if event.button() == Qt.MouseButton.LeftButton:
            self._drag_offset = event.globalPosition().toPoint() - self.window().frameGeometry().topLeft()
            self.dragging = True
            event.accept()
            return
        super().mousePressEvent(event)

    def mouseMoveEvent(self, event: QMouseEvent) -> None:
        if self._drag_offset is not None and event.buttons() & Qt.MouseButton.LeftButton:
            self.window().move(event.globalPosition().toPoint() - self._drag_offset)
            event.accept()
            return
        super().mouseMoveEvent(event)

    def mouseReleaseEvent(self, event: QMouseEvent) -> None:
        self._drag_offset = None
        self.dragging = False
        super().mouseReleaseEvent(event)


def create_character_view() -> QQuickWidget:
    """Create the native 3D view; errors are visible through QQuickWidget.status."""
    view = DraggableCharacterView()
    view.setResizeMode(QQuickWidget.ResizeMode.SizeRootObjectToView)
    context: QQmlContext = view.rootContext()
    context.setContextProperty("characterModelUrl", QUrl.fromLocalFile(str(MODEL_PATH)).toString())
    view.setSource(QUrl.fromLocalFile(str(SCENE_PATH)))
    return view
