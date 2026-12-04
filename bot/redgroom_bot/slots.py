"""Свободные окна единственного мастера: график из config.json, длительность услуги по размеру, занятые записи, блокировки."""
from __future__ import annotations

from datetime import date, datetime, time, timedelta

from .config import Config
from .db import Repo, parse

WD = ["пн", "вт", "ср", "чт", "пт", "сб", "вс"]
MON = ["января", "февраля", "марта", "апреля", "мая", "июня", "июля", "августа", "сентября", "октября", "ноября", "декабря"]


def hm(s: str) -> time:
    h, m = s.split(":")
    return time(int(h), int(m))


def minutes_for(cfg: Config, service: str, size: str) -> int:
    return int(cfg.services[service]["minutes"][size])


def price_for(cfg: Config, service: str, size: str) -> int:
    return int(cfg.services[service]["price"][size])


def works_on(cfg: Config, day: date) -> bool:
    return day.isoweekday() in cfg.schedule["days"]


def free_slots(cfg: Config, repo: Repo, day: date, minutes: int, exclude_id: int | None = None) -> list[str]:
    sch = cfg.schedule
    if not works_on(cfg, day) or repo.is_blocked(day):
        return []
    start = datetime.combine(day, hm(sch["open"]))
    close = datetime.combine(day, hm(sch["close"]))
    earliest = cfg.now() + timedelta(minutes=int(sch.get("lead_minutes", 60)))
    busy = [(parse(b["start"]), parse(b["start"]) + timedelta(minutes=b["minutes"]))
            for b in repo.active_on(day) if b["id"] != exclude_id]
    out, t, step = [], start, timedelta(minutes=int(sch["step_minutes"]))
    while t + timedelta(minutes=minutes) <= close:
        end = t + timedelta(minutes=minutes)
        if t >= earliest and all(end <= s or t >= e for s, e in busy):
            out.append(t.strftime("%H:%M"))
        t += step
    return out


def free_days(cfg: Config, repo: Repo, minutes: int, limit: int = 6, exclude_id: int | None = None) -> list[date]:
    today = cfg.now().date()
    days = []
    for i in range(int(cfg.schedule.get("horizon_days", 14)) + 1):
        d = today + timedelta(days=i)
        if free_slots(cfg, repo, d, minutes, exclude_id):
            days.append(d)
        if len(days) >= limit:
            break
    return days


def day_label(d: date, today: date | None = None) -> str:
    if today and d == today:
        return f"сегодня, {d.day}"
    if today and d == today + timedelta(days=1):
        return f"завтра, {d.day}"
    return f"{WD[d.weekday()]}, {d.day} {MON[d.month - 1][:3]}"


def long_date(dt: datetime) -> str:
    return f"{WD[dt.weekday()]}, {dt.day} {MON[dt.month - 1]}, {dt:%H:%M}"
