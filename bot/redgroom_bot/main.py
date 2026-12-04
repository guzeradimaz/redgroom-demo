"""Точка входа: Telegram-бот (long polling) + HTTP API + напоминания в одном процессе.

  python -m redgroom_bot.main           # запуск
  python -m redgroom_bot.main --check   # сухой прогон без токена: конфиг, окна, БД, диспетчер, API
"""
from __future__ import annotations

import asyncio
import logging
import sys
import tempfile

from aiogram import Bot, Dispatcher
from aiogram.client.default import DefaultBotProperties
from aiogram.enums import ParseMode
from aiogram.fsm.storage.memory import MemoryStorage
from aiogram.types import BotCommand

from .api import create_app
from .config import Config, load_config
from .db import Repo
from .handlers import client, demo, master
from .slots import free_days, minutes_for

log = logging.getLogger("redgroom")


def build_dispatcher(cfg: Config, repo: Repo) -> Dispatcher:
    dp = Dispatcher(storage=MemoryStorage())
    dp["cfg"] = cfg
    dp["repo"] = repo
    routers = (demo.router, master.router, client.router)
    for r in routers:  # роутеры модульные: при повторной сборке (--check, тесты) отцепляем от прошлого диспетчера
        r._parent_router = None
    dp.include_routers(*routers)
    return dp


async def set_commands(bot: Bot, cfg: Config) -> None:
    cmds = [BotCommand(command="start", description="Записаться и цены")]
    if cfg.demo_mode:
        cmds += [BotCommand(command="demo_admin", description="Демо: режим мастера"),
                 BotCommand(command="demo_tomorrow", description="Демо: напоминание за день"),
                 BotCommand(command="demo_6weeks", description="Демо: прошло 6 недель"),
                 BotCommand(command="demo_reset", description="Демо: сбросить мои записи")]
    await bot.set_my_commands(cmds)


def check() -> int:
    cfg = load_config()
    raw = cfg.raw
    for b in raw["breeds"]:
        assert b["size"] in cfg.sizes, b
    for s in raw["services"]:
        assert set(s["price"]) == set(cfg.sizes) == set(s["minutes"]), s["id"]
    assert all(1 <= d <= 7 for d in raw["schedule"]["days"])
    with tempfile.TemporaryDirectory() as tmp:
        repo = Repo(cfg, f"{tmp}/check.db")
        build_dispatcher(cfg, repo)
        create_app(cfg, repo)
        days = free_days(cfg, repo, minutes_for(cfg, "complex", "s"))
        assert days, "нет свободных дней - проверьте schedule"
        print(f"OK: breeds={len(raw['breeds'])} services={len(raw['services'])} "
              f"spitz_complex=от {raw['services'][0]['price']['s']} {cfg.cur} first_day={days[0]} "
              f"demo_mode={cfg.demo_mode} masters={len(cfg.master_ids)} "
              f"token={'set' if cfg.token else 'missing'} http={cfg.http_host}:{cfg.http_port}")
    return 0


async def run() -> None:
    from aiohttp import web

    from .scheduler import reminders_loop

    cfg = load_config()
    if not cfg.token:
        sys.exit("BOT_TOKEN не задан. Скопируйте .env.example в .env и вставьте токен от @BotFather.")
    repo = Repo(cfg)
    bot = Bot(cfg.token, default=DefaultBotProperties(parse_mode=ParseMode.HTML))
    dp = build_dispatcher(cfg, repo)
    await set_commands(bot, cfg)
    runner = web.AppRunner(create_app(cfg, repo))
    await runner.setup()
    await web.TCPSite(runner, cfg.http_host, cfg.http_port).start()
    loop = asyncio.create_task(reminders_loop(bot, cfg, repo))
    try:
        await dp.start_polling(bot, allowed_updates=dp.resolve_used_update_types())
    finally:
        loop.cancel()
        await runner.cleanup()
        await bot.session.close()


def main() -> None:
    logging.basicConfig(level=logging.INFO, format="%(asctime)s %(levelname)s %(name)s: %(message)s")
    if "--check" in sys.argv:
        sys.exit(check())
    asyncio.run(run())


if __name__ == "__main__":
    main()
