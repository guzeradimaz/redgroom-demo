"""Клиент: цена по породе -> услуга -> свободное окно -> кличка и особенности -> заявка мастеру.
Свободный текст вне записи - автоответ «мастер на стрижке» и пересылка мастеру."""
from __future__ import annotations

from datetime import date, datetime, timedelta
from html import escape

from aiogram import Bot, F, Router
from aiogram.filters import Command, CommandObject, CommandStart
from aiogram.fsm.context import FSMContext
from aiogram.types import CallbackQuery, Message

from .. import keyboards as K
from .. import texts as T
from ..config import Config
from ..db import Repo, parse, ts
from ..ops import notify_masters
from ..slots import free_days, free_slots, minutes_for
from ..states import Book

router = Router(name="client")


async def _send(target: Message | CallbackQuery, text: str, markup=None) -> None:
    m = target.message if isinstance(target, CallbackQuery) else target
    await m.answer(text, reply_markup=markup)
    if isinstance(target, CallbackQuery):
        await target.answer()


@router.message(CommandStart())
async def start(m: Message, command: CommandObject, cfg: Config, state: FSMContext):
    await state.clear()
    arg = (command.args or "").strip().lower()
    if arg in cfg.breeds:  # t.me/<bot>?start=spitz - пришли с визитки со страницы цены
        await m.answer(T.prices(cfg, arg), reply_markup=K.after_price(arg))
        return
    if cfg.is_master(m.from_user.id):
        await m.answer(T.master_hello())
        return
    await m.answer(T.hello(cfg), reply_markup=K.main_menu())


@router.message(Command("menu"))
async def menu(m: Message, cfg: Config, state: FSMContext):
    await state.clear()
    await m.answer(T.hello(cfg), reply_markup=K.main_menu())


@router.callback_query(F.data == "prices")
async def prices(c: CallbackQuery, cfg: Config):
    text = "\n\n".join(T.prices(cfg, None, s).rsplit("\n", 1)[0] for s in cfg.sizes)
    await _send(c, text + "\n\n<i>" + escape(cfg.raw["price_note"]) + "</i>", K.after_price(None))


@router.callback_query(F.data == "prep")
async def prep(c: CallbackQuery, cfg: Config):
    await _send(c, T.prep(cfg), K.book_here())


@router.callback_query(F.data == "contacts")
async def contacts(c: CallbackQuery, cfg: Config):
    await _send(c, T.contacts(cfg), K.book_here())


# ---------- запись ----------
@router.callback_query(F.data == "book")
async def book(c: CallbackQuery, cfg: Config, state: FSMContext):
    await state.clear()
    await state.set_state(Book.breed)
    await _send(c, "Какая порода?", K.breeds(cfg))


async def _ask_service(c: CallbackQuery, cfg: Config, state: FSMContext, breed: str | None, size: str):
    await state.update_data(breed=breed, size=size)
    await state.set_state(Book.service)
    who = cfg.breeds[breed]["name"] if breed else f"{cfg.sizes[size]['one']} порода"
    await _send(c, f"{who}. Что делаем? Цены примерные:", K.services(cfg, size))


@router.callback_query(F.data.startswith("bk:"))
async def book_breed_direct(c: CallbackQuery, cfg: Config, state: FSMContext):
    breed = c.data[3:]
    if breed not in cfg.breeds:
        return await book(c, cfg, state)
    await state.clear()
    await _ask_service(c, cfg, state, breed, cfg.size_for(breed))


@router.callback_query(F.data.startswith("b:"))
async def pick_breed(c: CallbackQuery, cfg: Config, state: FSMContext):
    breed = c.data[2:]
    if breed not in cfg.breeds:
        return await c.answer()
    await _ask_service(c, cfg, state, breed, cfg.size_for(breed))


@router.callback_query(F.data.startswith("sz:"))
async def pick_size(c: CallbackQuery, cfg: Config, state: FSMContext):
    size = c.data[3:]
    if size not in cfg.sizes:
        return await c.answer()
    await _ask_service(c, cfg, state, None, size)


@router.callback_query(F.data.startswith("sv:"))
async def pick_service(c: CallbackQuery, cfg: Config, repo: Repo, state: FSMContext):
    sid = c.data[3:]
    d = await state.get_data()
    if sid not in cfg.services or "size" not in d:
        return await c.answer("Начните заново: /start", show_alert=True)
    await state.update_data(service=sid, minutes=minutes_for(cfg, sid, d["size"]))
    await show_days(c, cfg, repo, state)


async def show_days(target, cfg: Config, repo: Repo, state: FSMContext):
    d = await state.get_data()
    days = free_days(cfg, repo, d["minutes"], exclude_id=d.get("rebook_of")) if "minutes" in d else []
    if not days:
        await state.clear()
        return await _send(target, f"Свободных окон пока нет. Позвоните: {cfg.business['phone']}")
    await state.set_state(Book.day)
    await _send(target, "Выберите день:", K.days(days, cfg.now().date()))


@router.callback_query(F.data == "days")
async def back_to_days(c: CallbackQuery, cfg: Config, repo: Repo, state: FSMContext):
    await show_days(c, cfg, repo, state)


@router.callback_query(F.data.startswith("d:"))
async def pick_day(c: CallbackQuery, cfg: Config, repo: Repo, state: FSMContext):
    d = await state.get_data()
    try:
        day = date.fromisoformat(c.data[2:])
    except ValueError:
        return await c.answer()
    if "minutes" not in d:
        return await c.answer("Начните заново: /start", show_alert=True)
    slots = free_slots(cfg, repo, day, d["minutes"], exclude_id=d.get("rebook_of"))
    if not slots:
        await c.answer("Этот день уже занят")
        return await show_days(c, cfg, repo, state)
    await state.update_data(day=day.isoformat())
    await state.set_state(Book.time)
    await _send(c, "Во сколько?", K.times(slots))


@router.callback_query(F.data.startswith("t:"))
async def pick_time(c: CallbackQuery, cfg: Config, repo: Repo, state: FSMContext):
    d = await state.get_data()
    t = c.data[2:]
    if "day" not in d:
        return await c.answer("Начните заново: /start", show_alert=True)
    if t not in free_slots(cfg, repo, date.fromisoformat(d["day"]), d["minutes"], exclude_id=d.get("rebook_of")):
        await c.answer("Это время только что заняли")
        return await show_days(c, cfg, repo, state)
    await state.update_data(start=f"{d['day']} {t}")
    if d.get("pet"):
        return await _ask_notes(c, state)
    await state.set_state(Book.pet)
    await _send(c, "Как зовут питомца?")


async def _ask_notes(target, state: FSMContext):
    await state.set_state(Book.notes)
    await _send(target, "Особенности: боится фена, кусается, колтуны, аллергия?\nНапишите или нажмите «Пропустить».", K.skip())


@router.message(Book.pet, F.text)
async def got_pet(m: Message, state: FSMContext):
    await state.update_data(pet=m.text.strip()[:40])
    await _ask_notes(m, state)


async def _confirm(target, cfg: Config, state: FSMContext):
    await state.set_state(Book.confirm)
    await _send(target, "Проверьте заявку:\n" + T.summary(cfg, await state.get_data()), K.confirm())


@router.message(Book.notes, F.text)
async def got_notes(m: Message, cfg: Config, state: FSMContext):
    await state.update_data(notes=m.text.strip()[:300])
    await _confirm(m, cfg, state)


@router.callback_query(Book.notes, F.data == "skip")
async def skip_notes(c: CallbackQuery, cfg: Config, state: FSMContext):
    await state.update_data(notes="")
    await _confirm(c, cfg, state)


@router.callback_query(F.data == "cancel")
async def cancel(c: CallbackQuery, cfg: Config, state: FSMContext):
    await state.clear()
    await _send(c, "Хорошо, отменила. Если что - я здесь.", K.main_menu())


@router.callback_query(Book.confirm, F.data == "ok")
async def submit(c: CallbackQuery, bot: Bot, cfg: Config, repo: Repo, state: FSMContext):
    d = await state.get_data()
    start = parse(d["start"])
    if start.strftime("%H:%M") not in free_slots(cfg, repo, start.date(), d["minutes"], exclude_id=d.get("rebook_of")):
        await c.answer("Это время только что заняли")
        return await show_days(c, cfg, repo, state)
    old = d.get("rebook_of")
    if old:
        ob = repo.get(old)
        if ob and ob["status"] in ("pending", "confirmed", "moved"):
            repo.set(old, status="cancelled")
    u = c.from_user
    bid = repo.add_booking(client_id=u.id, client_name=u.full_name, username=u.username, breed=d.get("breed"),
                           size=d["size"], service=d["service"], pet=d.get("pet"), notes=d.get("notes") or "",
                           start=d["start"], minutes=d["minutes"])
    await state.clear()
    tail = "\n<i>Демо: мастера пока нет - /demo_admin, и заявки пойдут вам.</i>" if cfg.demo_mode and not cfg.master_ids else ""
    await _send(c, "Заявка у мастера ✅ Она подтвердит здесь, обычно в течение пары часов." + tail)
    await notify_masters(bot, cfg, T.master_card(cfg, repo.get(bid)) + (f"\n<i>Перенос с заявки #{old}</i>" if old else ""),
                         K.master_card(bid))


@router.callback_query(F.data.startswith("re:"))
async def rebook(c: CallbackQuery, cfg: Config, repo: Repo, state: FSMContext):
    """Выбрать другое время / записаться снова - с теми же породой, услугой и кличкой."""
    b = repo.get(int(c.data[3:])) if c.data[3:].isdigit() else None
    if not b or b["client_id"] != c.from_user.id:
        return await c.answer()
    await state.clear()
    active = b["status"] in ("pending", "confirmed", "moved")
    await state.update_data(breed=b["breed"], size=b["size"], service=b["service"], pet=b["pet"], notes=b["notes"],
                            minutes=minutes_for(cfg, b["service"], b["size"]), rebook_of=b["id"] if active else None)
    await show_days(c, cfg, repo, state)


@router.callback_query(F.data.startswith("r:"))
async def reminder_answer(c: CallbackQuery, bot: Bot, cfg: Config, repo: Repo, state: FSMContext):
    _, act, bid = c.data.split(":")
    b = repo.get(int(bid))
    if not b or b["client_id"] != c.from_user.id:
        return await c.answer()
    await c.message.edit_reply_markup(reply_markup=None)
    if act == "yes":
        await _send(c, "Отлично, ждём! 🐾")
        await notify_masters(bot, cfg, f"👍 #{b['id']} {escape(b['pet'] or '')}: клиент подтвердил визит {parse(b['start']):%d.%m %H:%M}")
    else:
        await notify_masters(bot, cfg, f"🔁 #{b['id']} {escape(b['pet'] or '')}: клиент переносит визит {parse(b['start']):%d.%m %H:%M}")
        await rebook(c, cfg, repo, state)


# ---------- автоответ ----------
@router.message(F.text & ~F.text.startswith("/"))
async def free_text(m: Message, bot: Bot, cfg: Config, repo: Repo, state: FSMContext):
    if await state.get_state():
        return await m.answer("Выберите вариант кнопкой выше или /start, чтобы начать заново.")
    now = cfg.now()
    cur = repo.current_at(now)
    if repo.busy() or cur:
        until = (parse(cur["start"]) + timedelta(minutes=cur["minutes"])).strftime("%H:%M") if cur and not repo.busy() else None
        await m.answer(T.busy_reply(cfg, until), reply_markup=K.book_here())
    else:
        await m.answer("Передала мастеру, она ответит здесь.\nА записаться можно сразу:", reply_markup=K.book_here())
    u = m.from_user
    who = f"@{escape(u.username)}" if u.username else escape(u.full_name)
    await notify_masters(bot, cfg, f"💬 {who}: {escape(m.text[:500])}")
