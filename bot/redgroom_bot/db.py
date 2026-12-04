"""SQLite: записи (единственный календарь мастера), заблокированные дни, режим «на стрижке»."""
from __future__ import annotations

import sqlite3
from datetime import date, datetime, timedelta
from pathlib import Path

from .config import Config

FMT = "%Y-%m-%d %H:%M"
ACTIVE = ("pending", "confirmed")  # занимают время в календаре

SCHEMA = """
CREATE TABLE IF NOT EXISTS bookings(
  id INTEGER PRIMARY KEY AUTOINCREMENT,
  client_id INTEGER NOT NULL,
  client_name TEXT, username TEXT,
  breed TEXT, size TEXT NOT NULL, service TEXT NOT NULL,
  pet TEXT, notes TEXT,
  start TEXT NOT NULL, minutes INTEGER NOT NULL,
  status TEXT NOT NULL DEFAULT 'pending',   -- pending | confirmed | moved | cancelled | done
  reminded INTEGER NOT NULL DEFAULT 0,
  followup_at TEXT, followup_sent INTEGER NOT NULL DEFAULT 0,
  created TEXT NOT NULL
);
CREATE INDEX IF NOT EXISTS ix_b_start ON bookings(start);
CREATE TABLE IF NOT EXISTS blocks(day TEXT PRIMARY KEY);
CREATE TABLE IF NOT EXISTS settings(key TEXT PRIMARY KEY, value TEXT);
"""


def ts(d: datetime) -> str:
    return d.strftime(FMT)


def parse(s: str) -> datetime:
    return datetime.strptime(s, FMT)


class Repo:
    def __init__(self, cfg: Config, path: str | None = None):
        self.cfg = cfg
        path = path or cfg.db_path
        if path != ":memory:":
            Path(path).parent.mkdir(parents=True, exist_ok=True)
        self.c = sqlite3.connect(path)
        self.c.row_factory = sqlite3.Row
        self.c.executescript(SCHEMA)

    # --- записи ---
    def add_booking(self, **kw) -> int:
        kw.setdefault("created", ts(self.cfg.now()))
        cols = ",".join(kw)
        cur = self.c.execute(f"INSERT INTO bookings({cols}) VALUES({','.join('?' * len(kw))})", tuple(kw.values()))
        self.c.commit()
        return cur.lastrowid

    def get(self, bid: int) -> sqlite3.Row | None:
        return self.c.execute("SELECT * FROM bookings WHERE id=?", (bid,)).fetchone()

    def set(self, bid: int, **kw) -> None:
        sets = ",".join(f"{k}=?" for k in kw)
        self.c.execute(f"UPDATE bookings SET {sets} WHERE id=?", (*kw.values(), bid))
        self.c.commit()

    def active_on(self, day: date) -> list[sqlite3.Row]:
        return self.c.execute(
            f"SELECT * FROM bookings WHERE substr(start,1,10)=? AND status IN {ACTIVE} ORDER BY start",
            (day.isoformat(),)).fetchall()

    def range(self, d1: date, d2: date, statuses=ACTIVE) -> list[sqlite3.Row]:
        q = ",".join("?" * len(statuses))
        return self.c.execute(
            f"SELECT * FROM bookings WHERE substr(start,1,10) BETWEEN ? AND ? AND status IN ({q}) ORDER BY start",
            (d1.isoformat(), d2.isoformat(), *statuses)).fetchall()

    def by_status(self, *statuses) -> list[sqlite3.Row]:
        q = ",".join("?" * len(statuses))
        return self.c.execute(f"SELECT * FROM bookings WHERE status IN ({q}) ORDER BY start", statuses).fetchall()

    def of_client(self, uid: int) -> list[sqlite3.Row]:
        return self.c.execute("SELECT * FROM bookings WHERE client_id=? ORDER BY start", (uid,)).fetchall()

    def current_at(self, t: datetime) -> sqlite3.Row | None:
        """Запись, которая идёт прямо сейчас (мастер на стрижке)."""
        for b in self.active_on(t.date()):
            s = parse(b["start"])
            if b["status"] == "confirmed" and s <= t < s + timedelta(minutes=b["minutes"]):
                return b
        return None

    def reset_client(self, uid: int) -> None:
        self.c.execute("DELETE FROM bookings WHERE client_id=?", (uid,))
        self.c.commit()

    # --- блокировка дней ---
    def is_blocked(self, day: date) -> bool:
        return self.c.execute("SELECT 1 FROM blocks WHERE day=?", (day.isoformat(),)).fetchone() is not None

    def toggle_block(self, day: date) -> bool:
        if self.is_blocked(day):
            self.c.execute("DELETE FROM blocks WHERE day=?", (day.isoformat(),))
            on = False
        else:
            self.c.execute("INSERT INTO blocks(day) VALUES(?)", (day.isoformat(),))
            on = True
        self.c.commit()
        return on

    # --- режим «на стрижке» ---
    def busy(self) -> bool:
        r = self.c.execute("SELECT value FROM settings WHERE key='busy'").fetchone()
        return bool(r and r["value"] == "1")

    def set_busy(self, on: bool) -> None:
        self.c.execute("INSERT INTO settings(key,value) VALUES('busy',?) ON CONFLICT(key) DO UPDATE SET value=excluded.value",
                       ("1" if on else "0",))
        self.c.commit()
