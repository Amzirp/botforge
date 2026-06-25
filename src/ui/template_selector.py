from __future__ import annotations

from PyQt6.QtCore import pyqtSignal
from PyQt6.QtWidgets import QListWidget, QListWidgetItem, QWidget


class TemplateSelector(QListWidget):
    changed = pyqtSignal(str)

    def __init__(self, templates: dict[str, str], parent: QWidget | None = None):
        super().__init__(parent)
        self._keys: list[str] = []
        for key, label in templates.items():
            self._keys.append(key)
            self.addItem(QListWidgetItem(label))
        self.setCurrentRow(0)
        self.currentRowChanged.connect(self._on_row)

    def _on_row(self, row: int):
        if 0 <= row < len(self._keys):
            self.changed.emit(self._keys[row])

    def current(self) -> str:
        row = self.currentRow()
        return self._keys[row] if 0 <= row < len(self._keys) else ""
