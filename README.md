# botforge

Desktop app for generating Telegram bots from templates. Pick a template, fill the form, preview the code, export as folder or ZIP.

## Setup

```bash
pip install -r requirements.txt
python main.py
```

## Templates

| Template | Description |
|----------|-------------|
| **Echo bot** | Mirrors every message back to the user |
| **Command bot** | Define custom `/commands` with responses |
| **Menu bot** | Reply keyboard with buttons and mapped responses |
| **Scheduler bot** | Sends messages to chats on a time interval |

## Workflow

1. Select a template on the left
2. Fill in the form (bot name, token, commands/menu/schedule)
3. Click **generate** — preview the rendered code on the right
4. Click **export folder** or **export zip** to save the ready-to-run project

Generated bots use **aiogram 3.x** and run with `python bot.py`.

## Requirements

- Python 3.10+
- PyQt6
- Jinja2
