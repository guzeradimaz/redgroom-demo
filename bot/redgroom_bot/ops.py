"""Фоновые действия: напоминание за день, закрытие прошедших визитов, «Пора на стрижку» через N недель."""
from __future__ import annotations

import logging
from datetime import datetime, timedelta

from aiogram import Bot

from . import keyboards as K
from . import texts as T
from .config import Config
from .db import Repo, parse, ts

log = logging.getLogger(__name__)


async def notify_masters(bot: Bot, cfg: Config, text: str, markup=None) -> None:
    for mid in cfg.master_ids:
        try:
            await bot.send_message(mid, text, reply_markup=markup)
        except Exception:  # noqa: BLE001
            log.exception("notify master %s failed", mid)


async def send_reminder(bot: Bot, cfg: Config, repo: Repo, b) -> None:
    await bot.send_message(b["client_id"], T.reminder(cfg, b), reply_markup=K.reminder(b["id"]))
    repo.set(b["id"], reminded=1)


def close_visit(cfg: Config, repo: Repo, b) -> None:
    end = parse(b["start"]) + timedelta(minutes=b["minutes"])
    repo.set(b["id"], status="done", followup_at=ts(end + timedelta(weeks=cfg.weeks_for(b["breed"]))))


async def send_followup(bot: Bot, cfg: Config, repo: Repo, b) -> None:
    await bot.send_message(b["client_id"], T.followup(cfg, b), reply_markup=K.followup(b["id"]))
    repo.set(b["id"], followup_sent=1)


async def tick(bot: Bot, cfg: Config, repo: Repo, now: datetime | None = None) -> int:
    now = now or cfg.now()
    n = 0
    tomorrow = (now + timedelta(days=1)).date()
    if now.hour >= int(cfg.raw["reminder"]["day_before_hour"]):
        for b in repo.by_status("confirmed"):
            if not b["reminded"] and parse(b["start"]).date() == tomorrow:
                await send_reminder(bot, cfg, repo, b)
                n += 1
    for b in repo.by_status("confirmed"):
        if parse(b["start"]) + timedelta(minutes=b["minutes"]) <= now:
            close_visit(cfg, repo, b)
    for b in repo.by_status("done"):
        if not b["followup_sent"] and b["followup_at"] and parse(b["followup_at"]) <= now:
            await send_followup(bot, cfg, repo, b)
            n += 1
    return n
