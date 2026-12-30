"""Memory viewer dialog — view and manage stored memory items.

Opens from the tray/context menu "View memory". Lists saved memory items
(category, key, value, pinned) and lets the user delete selected items or
all items. Uses MemoryEngine's thread-safe API; no direct SQL here.
"""

from __future__ import annotations

import logging

from PySide6.QtCore import Qt
from PySide6.QtWidgets import (
    QDialog,
    QHBoxLayout,
    QLabel,
    QListWidget,
    QListWidgetItem,
    QMessageBox,
    QPushButton,
    QVBoxLayout,
)

from companion.modules.memory_engine import MemoryEngine

logger = logging.getLogger("companion.memory_panel")


class MemoryDialog(QDialog):
    """Simple read/delete viewer for persistent memory items."""

    def __init__(self, memory: MemoryEngine, parent=None) -> None:
        super().__init__(parent)
        self._memory = memory
        self._items: list[dict] = []
        self.setWindowTitle("Companion — Memory")
        self.setMinimumSize(420, 360)
        self.resize(460, 420)
        self.setStyleSheet(
            "QWidget { background-color: #1a1a2e; color: #e8e8f0; }"
            "QListWidget { background-color: #22223a; border: 1px solid #3a3a5c;"
            " border-radius: 6px; padding: 4px; }"
            "QListWidget::item { padding: 4px; }"
            "QPushButton { background-color: #3a7bd5; color: white; border: none;"
            " border-radius: 6px; padding: 6px 14px; }"
            "QPushButton:hover { background-color: #4a8be5; }"
        )

        root = QVBoxLayout(self)
        root.setContentsMargins(12, 12, 12, 12)
        root.setSpacing(8)

        self._summary = QLabel("")
        self._summary.setStyleSheet("color: #8888aa;")
        root.addWidget(self._summary)

        self._list = QListWidget()
        self._list.setSelectionMode(QListWidget.SelectionMode.ExtendedSelection)
        root.addWidget(self._list, stretch=1)

        buttons = QHBoxLayout()
        refresh_btn = QPushButton("Refresh")
        refresh_btn.clicked.connect(self.refresh)
        buttons.addWidget(refresh_btn)

        delete_btn = QPushButton("Delete selected")
        delete_btn.clicked.connect(self._delete_selected)
        buttons.addWidget(delete_btn)

        clear_btn = QPushButton("Clear all")
        clear_btn.clicked.connect(self._clear_all)
        buttons.addWidget(clear_btn)
        buttons.addStretch()

        close_btn = QPushButton("Close")
        close_btn.clicked.connect(self.hide)
        buttons.addWidget(close_btn)
        root.addLayout(buttons)

        self.refresh()

    def refresh(self) -> None:
        self._list.clear()
        self._items = self._memory.list_memory()
        for item in self._items:
            pin = "📌 " if item.get("pinned") else ""
            text = (
                f"{pin}[{item['category']}] {item['key']}: {item['value']}"
            )
            entry = QListWidgetItem(text)
            entry.setData(Qt.ItemDataRole.UserRole, item["id"])
            self._list.addItem(entry)
        count = len(self._items)
        self._summary.setText(
            f"{count} memory item(s). Pinned facts are injected into AI prompts."
            if count
            else "No memory items yet. Pinned facts appear here."
        )

    def _delete_selected(self) -> None:
        selected = self._list.selectedItems()
        if not selected:
            return
        for entry in selected:
            item_id = entry.data(Qt.ItemDataRole.UserRole)
            if item_id is not None:
                self._memory.delete_memory(int(item_id))
        logger.info("Deleted %d memory item(s) from viewer.", len(selected))
        self.refresh()

    def _clear_all(self) -> None:
        if not self._items:
            return
        answer = QMessageBox.question(
            self,
            "Clear memory",
            "Delete all stored memory items? This cannot be undone.",
            QMessageBox.StandardButton.Yes | QMessageBox.StandardButton.No,
        )
        if answer == QMessageBox.StandardButton.Yes:
            self._memory.clear_memory()
            logger.info("Cleared all memory items from viewer.")
            self.refresh()

    def closeEvent(self, event) -> None:  # type: ignore[override]
        event.ignore()
        self.hide()
