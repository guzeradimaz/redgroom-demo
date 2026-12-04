"""Фоновый цикл: раз в 5 минут ops.tick (напоминания за день и «Пора на стрижку»)."""
from __future__ import annotations

import asyncio
import logging

from aiogram import Bot

from .config import Config
from .db import Repo
from .ops import tick

log = logging.getLogger(__name__)


async def reminders_loop(bot: Bot, cfg: Config, repo: Repo, every: int = 300) -> None:
    while True:
        try:
            n = await tick(bot, cfg, repo)
            if n:
                log.info("sent %s reminders", n)
        except Exception:  # noqa: BLE001
            log.exception("reminders tick failed")
        await asyncio.sleep(every)
