from __future__ import annotations

from PyQt6.QtCore import Qt, QThread, pyqtSignal
from PyQt6.QtWidgets import (
    QFileDialog, QHBoxLayout, QLabel, QMainWindow,
    QMessageBox, QPushButton, QSplitter, QStatusBar,
    QVBoxLayout, QWidget,
)

from .template_selector import TemplateSelector
from .form_editor import FormEditor
from .code_preview import CodePreview
from ..generator.generator import generate, export_zip, export_dir, TEMPLATE_KINDS


class GenerateThread(QThread):
    done = pyqtSignal(dict, str)

    def __init__(self, kind: str, params: dict):
        super().__init__()
        self._kind = kind
        self._params = params

    def run(self):
        result = generate(self._kind, self._params)
        self.done.emit(result.files, result.error)


class MainWindow(QMainWindow):
    def __init__(self):
        super().__init__()
        self.setWindowTitle("botforge")
        self.resize(1200, 720)
        self._files: dict[str, str] = {}
        self._build_ui()

    def _build_ui(self):
        central = QWidget()
        self.setCentralWidget(central)
        root = QVBoxLayout(central)
        root.setContentsMargins(0, 0, 0, 0)
        root.setSpacing(0)

        splitter = QSplitter(Qt.Orientation.Horizontal)
        root.addWidget(splitter)

        left = QWidget()
        left.setMaximumWidth(300)
        left.setMinimumWidth(240)
        left_layout = QVBoxLayout(left)
        left_layout.setContentsMargins(12, 12, 12, 12)
        left_layout.setSpacing(8)

        left_layout.addWidget(QLabel("template"))
        self.selector = TemplateSelector(TEMPLATE_KINDS)
        self.selector.changed.connect(self._on_template_changed)
        left_layout.addWidget(self.selector)

        left_layout.addSpacing(8)

        self.gen_btn = QPushButton("generate")
        self.gen_btn.clicked.connect(self._generate)
        left_layout.addWidget(self.gen_btn)

        self.save_dir_btn = QPushButton("export folder…")
        self.save_dir_btn.clicked.connect(self._export_dir)
        self.save_dir_btn.setEnabled(False)
        left_layout.addWidget(self.save_dir_btn)

        self.save_zip_btn = QPushButton("export zip…")
        self.save_zip_btn.clicked.connect(self._export_zip)
        self.save_zip_btn.setEnabled(False)
        left_layout.addWidget(self.save_zip_btn)

        left_layout.addStretch()
        splitter.addWidget(left)

        middle = QWidget()
        middle.setMinimumWidth(320)
        mid_layout = QVBoxLayout(middle)
        mid_layout.setContentsMargins(0, 0, 0, 0)
        self.form = FormEditor()
        mid_layout.addWidget(self.form)
        splitter.addWidget(middle)

        self.preview = CodePreview()
        splitter.addWidget(self.preview)

        splitter.setSizes([260, 360, 580])

        self.status_bar = QStatusBar()
        self.setStatusBar(self.status_bar)

        self._on_template_changed(list(TEMPLATE_KINDS.keys())[0])

    def _on_template_changed(self, kind: str):
        self.form.set_template(kind)
        self._files = {}
        self.preview.clear()
        self.save_dir_btn.setEnabled(False)
        self.save_zip_btn.setEnabled(False)

    def _generate(self):
        kind = self.selector.current()
        params = self.form.collect()
        if not params.get("token"):
            self.status_bar.showMessage("bot token is required", 3000)
            return

        self.gen_btn.setEnabled(False)
        self.status_bar.showMessage("generating…")

        self._thread = GenerateThread(kind, params)
        self._thread.done.connect(self._on_generated)
        self._thread.start()

    def _on_generated(self, files: dict, error: str):
        self.gen_btn.setEnabled(True)
        if error:
            self.status_bar.showMessage(f"error: {error}", 5000)
            return
        self._files = files
        self.preview.set_files(files)
        self.save_dir_btn.setEnabled(True)
        self.save_zip_btn.setEnabled(True)
        self.status_bar.showMessage(f"generated {len(files)} files", 3000)

    def _export_dir(self):
        path = QFileDialog.getExistingDirectory(self, "select destination folder")
        if not path:
            return
        try:
            export_dir(self._files, path)
            self.status_bar.showMessage(f"exported to {path}", 4000)
        except Exception as e:
            QMessageBox.critical(self, "export error", str(e))

    def _export_zip(self):
        path, _ = QFileDialog.getSaveFileName(self, "save zip", "bot.zip", "ZIP files (*.zip)")
        if not path:
            return
        try:
            data = export_zip(self._files)
            with open(path, "wb") as f:
                f.write(data)
            self.status_bar.showMessage(f"saved {path}", 4000)
        except Exception as e:
            QMessageBox.critical(self, "export error", str(e))
