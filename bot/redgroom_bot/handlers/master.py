"""Мастер (MASTER_IDS): подтверждение заявок, неделя, блокировка дней, режим «на стрижке»."""
from __future__ import annotations

from datetime import date, timedelta
from html import escape

from aiogram import Bot, F, Router
from aiogram.filters import BaseFilter, Command
from aiogram.types import CallbackQuery, Message, TelegramObject

from .. import keyboards as K
from .. import texts as T
from ..config import Config
from ..db import Repo, parse
from ..slots import day_label, long_date, works_on

router = Router(name="master")


class IsMaster(BaseFilter):
    async def __call__(self, event: TelegramObject, cfg: Config) -> bool:
        u = getattr(event, "from_user", None)
        return bool(u and cfg.is_master(u.id))


router.message.filter(IsMaster())
router.callback_query.filter(IsMaster())


@router.callback_query(F.data.startswith("m:"))
async def decide(c: CallbackQuery, bot: Bot, cfg: Config, repo: Repo):
    _, act, bid = c.data.split(":")
    b = repo.get(int(bid))
    if not b or b["status"] != "pending":
        return await c.answer("Заявка уже обработана")
    await c.message.edit_reply_markup(reply_markup=None)
    when = long_date(parse(b["start"]))
    if act == "ok":
        repo.set(b["id"], status="confirmed")
        await bot.send_message(b["client_id"], f"Мастер подтвердила ✅\n{T.summary(cfg, dict(b))}\n"
                                               f"Накануне пришлю напоминание.")
        await c.message.answer(f"✅ #{b['id']} подтверждена: {when}")
    else:
        repo.set(b["id"], status="moved")
        await bot.send_message(b["client_id"], f"В {when} мастер не успевает 🙏\nВыберите другое время:",
                               reply_markup=K.rebook(b["id"]))
        await c.message.answer(f"🕑 #{b['id']}: клиенту отправлен выбор другого времени")
    await c.answer()


@router.message(Command("week"))
async def week(m: Message, cfg: Config, repo: Repo):
    today = cfg.now().date()
    out = []
    for i in range(7):
        d = today + timedelta(days=i)
        if not works_on(cfg, d):
            continue
        if repo.is_blocked(d):
            out.append(f"<b>{day_label(d, today)}</b> - ⛔ закрыт")
            continue
        rows = repo.active_on(d)
        lines = [f"  {parse(b['start']):%H:%M} {escape(b['pet'] or '?')}, {cfg.services[b['service']]['name'].lower()}"
                 + (" (ждёт ✅)" if b["status"] == "pending" else "") for b in rows]
        out.append(f"<b>{day_label(d, today)}</b>" + ("\n" + "\n".join(lines) if lines else " - свободно"))
    await m.answer("🗓 Неделя\n" + "\n".join(out))


@router.message(Command("block"))
async def block(m: Message, cfg: Config, repo: Repo):
    await m.answer("Закрыть или открыть день (⛔ - закрыт, клиенты его не видят):",
                   reply_markup=K.block_days(cfg, repo, cfg.now().date()))


@router.callback_query(F.data.startswith("blk:"))
async def toggle_block(c: CallbackQuery, cfg: Config, repo: Repo):
    d = date.fromisoformat(c.data[4:])
    on = repo.toggle_block(d)
    await c.message.edit_reply_markup(reply_markup=K.block_days(cfg, repo, cfg.now().date()))
    await c.answer(f"{day_label(d)}: {'закрыт' if on else 'открыт'}")


def _busy_text(on: bool, cfg: Config) -> str:
    return ("Режим «на стрижке» включён. Клиентам отвечаю:\n«" + T.busy_reply(cfg) + "»") if on \
        else "Режим «на стрижке» выключен. Во время записей он включается сам."


@router.message(Command("busy"))
async def busy(m: Message, cfg: Config, repo: Repo):
    on = not repo.busy()
    repo.set_busy(on)
    await m.answer(_busy_text(on, cfg), reply_markup=K.busy(on))


@router.callback_query(F.data == "busy")
async def busy_cb(c: CallbackQuery, cfg: Config, repo: Repo):
    on = not repo.busy()
    repo.set_busy(on)
    await c.message.edit_text(_busy_text(on, cfg), reply_markup=K.busy(on))
    await c.answer()


@router.message(F.text & ~F.text.startswith("/"))
async def master_text(m: Message):
    await m.answer(T.master_hello())
