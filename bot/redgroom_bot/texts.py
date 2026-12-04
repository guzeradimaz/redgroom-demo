"""Тексты бота: коротко, по 1-3 строки. Цены всегда «от» и «примерно»."""
from __future__ import annotations

from html import escape

from .config import Config
from .db import parse
from .slots import long_date, minutes_for, price_for


def dur(m: int) -> str:
    h, mm = divmod(int(m), 60)
    if not h:
        return f"{mm} мин"
    return f"{h} ч" + (f" {mm} мин" if mm else "")


def hello(cfg: Config) -> str:
    b = cfg.business
    return (f"Здравствуйте! Это <b>{escape(b['name'])}</b> - {escape(b['tagline'])}.\n"
            "Здесь можно узнать цену и записаться на свободное время.")


def master_hello() -> str:
    return ("Вы мастер. Заявки приходят сюда с кнопкой «Подтвердить».\n"
            "/week - неделя, /block - закрыть день, /busy - режим «на стрижке».")


def prices(cfg: Config, breed: str | None = None, size: str | None = None) -> str:
    size = cfg.size_for(breed, size)
    head = (f"<b>{escape(cfg.breeds[breed]['name'])}</b>" if breed in cfg.breeds
            else f"<b>{cfg.sizes[size]['name']} породы</b>") + ", примерно:"
    lines = [f"{s['name']} - от {price_for(cfg, s['id'], size)} {cfg.cur}, ~{dur(minutes_for(cfg, s['id'], size))}"
             for s in cfg.raw["services"]]
    return head + "\n" + "\n".join(lines) + "\n<i>Точнее скажет мастер после осмотра.</i>"


def prep(cfg: Config) -> str:
    return "<b>Как подготовить питомца</b>\n" + "\n".join(f"• {escape(p)}" for p in cfg.raw["prep"])


def contacts(cfg: Config) -> str:
    b, s = cfg.business, cfg.schedule
    return (f"📍 Минск, {escape(b['address'])}\n📞 {b['phone']}\n"
            f"🕙 {s['days_text']}, {s['open']}-{s['close']} (примерно)")


def summary(cfg: Config, d: dict) -> str:
    size = d["size"]
    who = cfg.breeds[d["breed"]]["name"] if d.get("breed") in cfg.breeds else f"{cfg.sizes[size]['one']} порода"
    lines = [f"🐾 {escape(d.get('pet') or '-')}, {escape(who.lower() if not d.get('breed') else who)}",
             f"✂️ {cfg.services[d['service']]['name']} - от {price_for(cfg, d['service'], size)} {cfg.cur}",
             f"🗓 {long_date(parse(d['start']))}"]
    if d.get("notes"):
        lines.append(f"📝 {escape(d['notes'])}")
    return "\n".join(lines)


def master_card(cfg: Config, b) -> str:
    user = f"@{escape(b['username'])}" if b["username"] else escape(b["client_name"] or "клиент")
    return f"<b>Новая заявка #{b['id']}</b> от {user}\n" + summary(cfg, dict(b))


def busy_reply(cfg: Config, until: str | None = None) -> str:
    return cfg.raw["busy"]["text"].format(until=until or cfg.raw["busy"]["reply_until"])


def reminder(cfg: Config, b) -> str:
    return (f"Напоминаю: завтра в {parse(b['start']):%H:%M} {escape(b['pet'] or 'питомец')} на груминге.\n"
            f"📍 {escape(cfg.business['address'])}. Всё в силе?")


def followup(cfg: Config, b) -> str:
    w = cfg.weeks_for(b["breed"])
    return (f"Пора на стрижку: <b>{escape(b['pet'] or 'питомец')}</b> ✂️\n"
            f"Прошло {w} недель с прошлого визита. Выберите удобное время.")
