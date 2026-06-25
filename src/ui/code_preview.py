from __future__ import annotations

from PyQt6.QtGui import QFont, QColor, QPalette, QSyntaxHighlighter, QTextCharFormat
from PyQt6.QtWidgets import (
    QHBoxLayout, QListWidget, QListWidgetItem,
    QPlainTextEdit, QSplitter, QWidget,
)
from PyQt6.QtCore import Qt
import re


class PythonHighlighter(QSyntaxHighlighter):
    def __init__(self, document):
        super().__init__(document)
        kw_fmt = QTextCharFormat()
        kw_fmt.setForeground(QColor("#c678dd"))

        str_fmt = QTextCharFormat()
        str_fmt.setForeground(QColor("#98c379"))

        comment_fmt = QTextCharFormat()
        comment_fmt.setForeground(QColor("#5c6370"))

        dec_fmt = QTextCharFormat()
        dec_fmt.setForeground(QColor("#e5c07b"))

        self._rules = [
            (re.compile(r'\b(import|from|as|def|class|if|else|elif|for|while|return|await|async|and|or|not|in|is|True|False|None|with|try|except|raise|pass|break|continue|lambda|yield)\b'), kw_fmt),
            (re.compile(r'@\w+'), dec_fmt),
            (re.compile(r'"[^"\\]*(?:\\.[^"\\]*)*"|\'[^\'\\]*(?:\\.[^\'\\]*)*\''), str_fmt),
            (re.compile(r'#.*'), comment_fmt),
        ]

    def highlightBlock(self, text: str):
        for pattern, fmt in self._rules:
            for m in pattern.finditer(text):
                self.setFormat(m.start(), m.end() - m.start(), fmt)


class CodePreview(QWidget):
    def __init__(self, parent: QWidget | None = None):
        super().__init__(parent)
        layout = QHBoxLayout(self)
        layout.setContentsMargins(0, 0, 0, 0)
        layout.setSpacing(0)

        splitter = QSplitter(Qt.Orientation.Horizontal)

        self._file_list = QListWidget()
        self._file_list.setMaximumWidth(180)
        self._file_list.currentTextChanged.connect(self._show_file)
        splitter.addWidget(self._file_list)

        self._editor = QPlainTextEdit()
        self._editor.setReadOnly(True)
        font = QFont("JetBrains Mono", 11)
        font.setStyleHint(QFont.StyleHint.Monospace)
        self._editor.setFont(font)

        palette = self._editor.palette()
        palette.setColor(QPalette.ColorRole.Base, QColor("#21252b"))
        palette.setColor(QPalette.ColorRole.Text, QColor("#abb2bf"))
        self._editor.setPalette(palette)
        self._hl = PythonHighlighter(self._editor.document())

        splitter.addWidget(self._editor)
        splitter.setSizes([180, 400])
        layout.addWidget(splitter)

        self._files: dict[str, str] = {}

    def set_files(self, files: dict[str, str]):
        self._files = files
        self._file_list.clear()
        for name in files:
            self._file_list.addItem(QListWidgetItem(name))
        if files:
            self._file_list.setCurrentRow(0)

    def _show_file(self, name: str):
        content = self._files.get(name, "")
        self._editor.setPlainText(content)

    def clear(self):
        self._files = {}
        self._file_list.clear()
        self._editor.clear()
