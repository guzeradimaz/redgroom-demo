"""config.json (цены, породы, длительность, график - один файл для визитки и бота) + переменные окружения (.env)."""
from __future__ import annotations

import json
import os
from dataclasses import dataclass, field
from datetime import datetime
from pathlib import Path
from zoneinfo import ZoneInfo

BOT_DIR = Path(__file__).resolve().parent.parent
DEFAULT_CONFIG = BOT_DIR / "config.json"


def _load_dotenv() -> None:
    try:
        from dotenv import load_dotenv
    except ImportError:  # pragma: no cover
        return
    load_dotenv(BOT_DIR / ".env")


def _ids(s: str) -> set[int]:
    return {int(x) for x in s.replace(" ", "").split(",") if x}


@dataclass
class Config:
    raw: dict
    tz: ZoneInfo
    token: str = ""
    master_ids: set[int] = field(default_factory=set)
    demo_mode: bool = True
    db_path: str = str(BOT_DIR / "data" / "redgroom.db")
    http_host: str = "127.0.0.1"
    http_port: int = 8826

    @property
    def business(self) -> dict:
        return self.raw["business"]

    @property
    def schedule(self) -> dict:
        return self.raw["schedule"]

    @property
    def breeds(self) -> dict[str, dict]:
        return {b["id"]: b for b in self.raw["breeds"]}

    @property
    def sizes(self) -> dict[str, dict]:
        return {s["id"]: s for s in self.raw["sizes"]}

    @property
    def services(self) -> dict[str, dict]:
        return {s["id"]: s for s in self.raw["services"]}

    @property
    def cur(self) -> str:
        return self.raw["currency"]

    def weeks_for(self, breed_id: str | None) -> int:
        b = self.breeds.get(breed_id or "")
        return int(b["weeks"]) if b and b.get("weeks") else int(self.raw["reminder"]["default_weeks"])

    def size_for(self, breed_id: str | None, size: str | None = None) -> str:
        if size in self.sizes:
            return size
        b = self.breeds.get(breed_id or "")
        return b["size"] if b else "s"

    def now(self) -> datetime:
        """Местное время без tzinfo (все даты в БД - местные)."""
        return datetime.now(self.tz).replace(tzinfo=None, second=0, microsecond=0)

    def is_master(self, uid: int) -> bool:
        return uid in self.master_ids


def parse_config(raw: dict, **env) -> Config:
    return Config(raw=raw, tz=ZoneInfo(raw.get("timezone", "Europe/Minsk")), **env)


def load_config(path: str | Path | None = None) -> Config:
    _load_dotenv()
    path = Path(path or os.getenv("CONFIG_PATH") or DEFAULT_CONFIG)
    raw = json.loads(path.read_text(encoding="utf-8"))
    env = dict(
        token=os.getenv("BOT_TOKEN", ""),
        master_ids=_ids(os.getenv("MASTER_IDS", "")),
        demo_mode=os.getenv("DEMO_MODE", "1") == "1",
        http_host=os.getenv("HTTP_HOST", "127.0.0.1"),
        http_port=int(os.getenv("HTTP_PORT", "8826")),
    )
    if os.getenv("DB_PATH"):
        env["db_path"] = os.getenv("DB_PATH")
    return parse_config(raw, **env)
