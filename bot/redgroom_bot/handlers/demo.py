"""Демо-команды (только DEMO_MODE=1): стать мастером, сбросить данные, перемотать время для напоминаний."""
from __future__ import annotations

from aiogram import Bot, Router
from aiogram.filters import BaseFilter, Command
from aiogram.fsm.context import FSMContext
from aiogram.types import Message, TelegramObject

from .. import ops
from ..config import Config
from ..db import Repo

router = Router(name="demo")


class DemoOnly(BaseFilter):
    async def __call__(self, event: TelegramObject, cfg: Config) -> bool:
        return cfg.demo_mode


router.message.filter(DemoOnly())


@router.message(Command("demo_admin"))
async def demo_admin(m: Message, cfg: Config, state: FSMContext):
    await state.clear()
    uid = m.from_user.id
    if uid in cfg.master_ids:
        cfg.master_ids.discard(uid)
        await m.answer("Демо: режим мастера выключен, вы снова клиент. /start")
    else:
        cfg.master_ids.add(uid)
        await m.answer("Демо: вы мастер. Заявки придут сюда.\n/week, /block, /busy. Повторите /demo_admin, чтобы выйти.")


@router.message(Command("demo_reset"))
async def demo_reset(m: Message, repo: Repo, state: FSMContext):
    await state.clear()
    repo.reset_client(m.from_user.id)
    repo.set_busy(False)
    await m.answer("Демо: ваши записи удалены. /start - начать заново.")


@router.message(Command("demo_tomorrow"))
async def demo_tomorrow(m: Message, bot: Bot, cfg: Config, repo: Repo):
    """Как будто наступил вечер перед визитом: напоминание по ближайшей записи."""
    rows = [b for b in repo.of_client(m.from_user.id) if b["status"] in ("pending", "confirmed")]
    if not rows:
        return await m.answer("Демо: нет активной записи. Сначала запишитесь и подтвердите её как мастер.")
    await ops.send_reminder(bot, cfg, repo, rows[0])


@router.message(Command("demo_6weeks"))
async def demo_weeks(m: Message, bot: Bot, cfg: Config, repo: Repo):
    """Как будто визит прошёл и прошло N недель: «Пора на стрижку»."""
    rows = [b for b in repo.of_client(m.from_user.id) if b["status"] in ("pending", "confirmed", "done") and not b["followup_sent"]]
    if not rows:
        return await m.answer("Демо: нет записи. Сначала запишитесь.")
    b = rows[-1]
    if b["status"] != "done":
        ops.close_visit(cfg, repo, b)
    await ops.send_followup(bot, cfg, repo, repo.get(b["id"]))
