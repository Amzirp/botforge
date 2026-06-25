from __future__ import annotations

import json
from typing import Any

from PyQt6.QtWidgets import (
    QFormLayout, QGroupBox, QLabel, QLineEdit,
    QPlainTextEdit, QScrollArea, QSizePolicy, QSpinBox,
    QVBoxLayout, QWidget,
)


class FormEditor(QScrollArea):
    def __init__(self, parent: QWidget | None = None):
        super().__init__(parent)
        self.setWidgetResizable(True)
        self._container = QWidget()
        self._layout = QVBoxLayout(self._container)
        self._layout.setContentsMargins(12, 12, 12, 12)
        self._layout.setSpacing(16)
        self.setWidget(self._container)
        self._widgets: dict[str, QWidget] = {}
        self._kind = ""

    def set_template(self, kind: str):
        self._kind = kind
        self._clear()
        self._widgets.clear()

        common = QGroupBox("common")
        form = QFormLayout(common)
        self._add_line(form, "bot_name", "Bot name", "MyBot")
        self._add_line(form, "token", "Bot token", "123456:ABC...")
        self._add_line(form, "start_text", "Start message", "Hello! I am ready.")
        self._add_line(form, "help_text", "Help message", "Use /help to see commands.")
        self._layout.addWidget(common)

        if kind == "command_bot":
            grp = QGroupBox("commands (one per line: name|description|response)")
            grp_layout = QVBoxLayout(grp)
            ta = QPlainTextEdit("weather|Get weather|Weather is sunny today!\ntime|Get time|Current time is 12:00")
            ta.setSizePolicy(QSizePolicy.Policy.Expanding, QSizePolicy.Policy.Expanding)
            ta.setMinimumHeight(120)
            grp_layout.addWidget(ta)
            self._widgets["commands_raw"] = ta
            self._layout.addWidget(grp)

        elif kind == "menu_bot":
            grp = QGroupBox("menu items (one per line: label|response)")
            grp_layout = QVBoxLayout(grp)
            ta = QPlainTextEdit("📰 News|Here are the latest news!\n🌤 Weather|Weather is sunny!\nℹ️ About|This is a demo bot.")
            ta.setMinimumHeight(120)
            grp_layout.addWidget(ta)
            self._widgets["menu_raw"] = ta
            grp2 = QGroupBox("buttons per row")
            g2l = QFormLayout(grp2)
            sp = QSpinBox()
            sp.setRange(1, 4)
            sp.setValue(2)
            g2l.addRow("columns", sp)
            self._widgets["columns"] = sp
            self._layout.addWidget(grp)
            self._layout.addWidget(grp2)

        elif kind == "scheduler_bot":
            grp = QGroupBox("target chat IDs (comma-separated)")
            gl = QVBoxLayout(grp)
            le = QLineEdit("-100123456789")
            gl.addWidget(le)
            self._widgets["chat_ids_raw"] = le
            self._layout.addWidget(grp)

            grp2 = QGroupBox("scheduled messages (one per line: interval_seconds|message)")
            g2l = QVBoxLayout(grp2)
            ta = QPlainTextEdit("3600|Hourly reminder: stay hydrated!\n86400|Daily report: all systems operational.")
            ta.setMinimumHeight(100)
            g2l.addWidget(ta)
            self._widgets["jobs_raw"] = ta
            self._layout.addWidget(grp2)

        self._layout.addStretch()

    def _add_line(self, form: QFormLayout, key: str, label: str, placeholder: str):
        le = QLineEdit()
        le.setPlaceholderText(placeholder)
        form.addRow(label, le)
        self._widgets[key] = le

    def _clear(self):
        while self._layout.count():
            item = self._layout.takeAt(0)
            if item.widget():
                item.widget().deleteLater()

    def collect(self) -> dict[str, Any]:
        def text(key: str) -> str:
            w = self._widgets.get(key)
            if isinstance(w, QLineEdit):
                return w.text().strip()
            if isinstance(w, QPlainTextEdit):
                return w.toPlainText().strip()
            return ""

        params: dict[str, Any] = {
            "bot_name": text("bot_name") or "MyBot",
            "token": text("token"),
            "start_text": text("start_text") or "Hello!",
            "help_text": text("help_text") or "Use /help.",
        }

        if self._kind == "command_bot":
            commands = []
            for line in text("commands_raw").splitlines():
                parts = [p.strip() for p in line.split("|")]
                if len(parts) >= 3:
                    commands.append({"name": parts[0], "description": parts[1], "response": parts[2]})
            params["commands"] = commands

        elif self._kind == "menu_bot":
            items = []
            for line in text("menu_raw").splitlines():
                parts = [p.strip() for p in line.split("|")]
                if len(parts) >= 2:
                    items.append({"label": parts[0], "response": parts[1]})
            cols_widget = self._widgets.get("columns")
            cols = cols_widget.value() if isinstance(cols_widget, QSpinBox) else 2
            rows = [items[i:i + cols] for i in range(0, len(items), cols)]
            params["menu_items"] = items
            params["button_rows"] = [[btn["label"] for btn in row] for row in rows]

        elif self._kind == "scheduler_bot":
            raw_ids = text("chat_ids_raw")
            chat_ids = [cid.strip() for cid in raw_ids.split(",") if cid.strip()]
            params["chat_ids"] = chat_ids
            jobs = []
            for line in text("jobs_raw").splitlines():
                parts = [p.strip() for p in line.split("|")]
                if len(parts) >= 2 and parts[0].isdigit():
                    jobs.append({"interval_seconds": int(parts[0]), "message": parts[1]})
            params["jobs"] = jobs

        return params
