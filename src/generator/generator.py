from __future__ import annotations

import io
import json
import os
import zipfile
from dataclasses import dataclass, field
from pathlib import Path
from typing import Any

from jinja2 import Environment, FileSystemLoader, select_autoescape

TEMPLATES_DIR = Path(__file__).parent.parent / "templates"

TEMPLATE_KINDS = {
    "echo_bot": "Echo bot",
    "command_bot": "Command bot",
    "menu_bot": "Menu bot",
    "scheduler_bot": "Scheduler bot",
}


@dataclass
class GeneratorResult:
    files: dict[str, str] = field(default_factory=dict)
    error: str = ""


def generate(kind: str, params: dict[str, Any]) -> GeneratorResult:
    tpl_dir = TEMPLATES_DIR / kind
    if not tpl_dir.exists():
        return GeneratorResult(error=f"unknown template: {kind}")

    env = Environment(
        loader=FileSystemLoader(str(tpl_dir)),
        autoescape=select_autoescape([]),
        keep_trailing_newline=True,
    )
    env.filters["tojson"] = json.dumps

    result = GeneratorResult()

    bot_tpl = env.get_template("bot.py.j2")
    result.files["bot.py"] = bot_tpl.render(**params)

    req_tpl_path = TEMPLATES_DIR / "requirements.txt.j2"
    req_env = Environment(loader=FileSystemLoader(str(TEMPLATES_DIR)))
    result.files["requirements.txt"] = req_env.get_template("requirements.txt.j2").render(**params)

    result.files[".env.example"] = f"BOT_TOKEN={params.get('token', 'YOUR_BOT_TOKEN_HERE')}\n"

    result.files["README.md"] = _make_readme(params.get("bot_name", "bot"), kind)

    return result


def export_zip(files: dict[str, str]) -> bytes:
    buf = io.BytesIO()
    with zipfile.ZipFile(buf, "w", zipfile.ZIP_DEFLATED) as zf:
        for name, content in files.items():
            zf.writestr(name, content)
    return buf.getvalue()


def export_dir(files: dict[str, str], dest: str) -> None:
    dest_path = Path(dest)
    dest_path.mkdir(parents=True, exist_ok=True)
    for name, content in files.items():
        target = dest_path / name
        target.parent.mkdir(parents=True, exist_ok=True)
        target.write_text(content, encoding="utf-8")


def _make_readme(name: str, kind: str) -> str:
    return f"""# {name}

Generated with botforge.

## Setup

```bash
pip install -r requirements.txt
```

## Run

```bash
python bot.py
```

Replace `BOT_TOKEN` in the script with your token from @BotFather.
"""
