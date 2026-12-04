"""Пишет public/data/data.js (window.RG = config.json) для визитки и эмуляторов: одни цены везде.

  python -m redgroom_bot.sync_public
"""
from __future__ import annotations

import json

from .config import BOT_DIR, DEFAULT_CONFIG

OUT = BOT_DIR.parent / "public" / "data" / "data.js"


def render() -> str:
    raw = json.loads(DEFAULT_CONFIG.read_text(encoding="utf-8"))
    return ("/* Сгенерировано из bot/config.json (python -m redgroom_bot.sync_public). Не править руками. */\n"
            "window.RG = " + json.dumps(raw, ensure_ascii=False, indent=1) + ";\n")


def main() -> None:
    OUT.parent.mkdir(parents=True, exist_ok=True)
    OUT.write_text(render(), encoding="utf-8")
    print(f"wrote {OUT}")


if __name__ == "__main__":
    main()
