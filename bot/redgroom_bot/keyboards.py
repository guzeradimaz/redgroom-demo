"""Инлайн-клавиатуры. callback_data короткие: префикс + id."""
from __future__ import annotations

from datetime import date, timedelta

from aiogram.types import InlineKeyboardButton as B
from aiogram.types import InlineKeyboardMarkup

from .config import Config
from .slots import day_label, price_for, works_on
from .texts import dur
from .slots import minutes_for


def kb(rows) -> InlineKeyboardMarkup:
    return InlineKeyboardMarkup(inline_keyboard=[[B(text=t, callback_data=d) for t, d in row] for row in rows])


def main_menu() -> InlineKeyboardMarkup:
    return kb([[("🗓 Записаться", "book")], [("💰 Цены", "prices"), ("✅ Как подготовить", "prep")], [("📍 Адрес и телефон", "contacts")]])


def after_price(breed: str | None) -> InlineKeyboardMarkup:
    return kb([[("🗓 Записаться", f"bk:{breed}" if breed else "book")], [("✅ Как подготовить", "prep")]])


def breeds(cfg: Config) -> InlineKeyboardMarkup:
    items = [(b["name"], f"b:{b['id']}") for b in cfg.raw["breeds"]]
    rows = [items[i:i + 2] for i in range(0, len(items), 2)]
    rows.append([(f"Другая: {s['one']}", f"sz:{s['id']}") for s in cfg.raw["sizes"]])
    return kb(rows)


def services(cfg: Config, size: str) -> InlineKeyboardMarkup:
    return kb([[(f"{s['name']} · от {price_for(cfg, s['id'], size)} {cfg.cur} · {dur(minutes_for(cfg, s['id'], size))}",
                 f"sv:{s['id']}")] for s in cfg.raw["services"]])


def days(days_: list[date], today: date) -> InlineKeyboardMarkup:
    items = [(day_label(d, today), f"d:{d.isoformat()}") for d in days_]
    return kb([items[i:i + 2] for i in range(0, len(items), 2)])


def times(slots: list[str]) -> InlineKeyboardMarkup:
    items = [(t, f"t:{t}") for t in slots]
    rows = [items[i:i + 4] for i in range(0, len(items), 4)]
    rows.append([("← Другой день", "days")])
    return kb(rows)


def skip() -> InlineKeyboardMarkup:
    return kb([[("Пропустить", "skip")]])


def confirm() -> InlineKeyboardMarkup:
    return kb([[("✅ Отправить заявку", "ok")], [("Изменить время", "days"), ("Отмена", "cancel")]])


def master_card(bid: int) -> InlineKeyboardMarkup:
    return kb([[("✅ Подтвердить", f"m:ok:{bid}"), ("🕑 Другое время", f"m:alt:{bid}")]])


def rebook(bid: int, text="🗓 Выбрать другое время") -> InlineKeyboardMarkup:
    return kb([[(text, f"re:{bid}")]])


def reminder(bid: int) -> InlineKeyboardMarkup:
    return kb([[("👍 Буду", f"r:yes:{bid}"), ("Перенести", f"r:move:{bid}")]])


def followup(bid: int) -> InlineKeyboardMarkup:
    return kb([[("🗓 Записаться снова", f"re:{bid}")]])


def book_here() -> InlineKeyboardMarkup:
    return kb([[("🗓 Записаться", "book")], [("💰 Цены", "prices")]])


def block_days(cfg: Config, repo, today: date) -> InlineKeyboardMarkup:
    items = []
    for i in range(14):
        d = today + timedelta(days=i)
        if not works_on(cfg, d):
            continue
        mark = "⛔" if repo.is_blocked(d) else "🟢"
        items.append((f"{mark} {day_label(d)}", f"blk:{d.isoformat()}"))
    return kb([items[i:i + 2] for i in range(0, len(items), 2)])


def busy(on: bool) -> InlineKeyboardMarkup:
    return kb([[("Выключить «на стрижке»" if on else "Включить «на стрижке»", "busy")]])
