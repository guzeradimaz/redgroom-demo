import datetime as dt

from aiogram.methods import SendMessage

from redgroom_bot import ops
from tests.conftest import CLIENT, MASTER, NOW, OTHER, cb, msg


async def feed(env, upd):
    dp, bot, _ = env
    await dp.feed_update(bot, upd)


async def book_spitz(env):
    _, _, s = env
    await feed(env, msg(CLIENT, "/start spitz"))
    assert "Шпиц" in s.last_text(CLIENT) and "от 50 BYN" in s.last_text(CLIENT)
    await feed(env, cb(CLIENT, "bk:spitz"))
    await feed(env, cb(CLIENT, "sv:complex"))
    assert any(b.callback_data == "d:2026-12-05" for b in s.buttons(CLIENT))
    await feed(env, cb(CLIENT, "d:2026-12-05"))
    await feed(env, cb(CLIENT, "t:11:00"))
    await feed(env, msg(CLIENT, "Буся"))
    await feed(env, msg(CLIENT, "боится фена"))
    assert "Буся" in s.last_text(CLIENT) and "боится фена" in s.last_text(CLIENT)
    await feed(env, cb(CLIENT, "ok"))


async def test_full_booking_and_confirm(env, repo):
    _, _, s = env
    await book_spitz(env)
    b = repo.of_client(CLIENT)[0]
    assert b["status"] == "pending" and b["start"] == "2026-12-05 11:00" and b["minutes"] == 120
    card = s.last(MASTER)
    assert "Новая заявка" in card.text and "Буся" in card.text
    assert [x.callback_data for x in s.buttons(MASTER)] == [f"m:ok:{b['id']}", f"m:alt:{b['id']}"]
    await feed(env, cb(MASTER, f"m:ok:{b['id']}"))
    assert repo.get(b["id"])["status"] == "confirmed"
    assert "подтвердила" in s.last_text(CLIENT)


async def test_slot_taken_for_other_client(env, cfg, repo):
    _, _, s = env
    await book_spitz(env)
    await feed(env, cb(OTHER, "bk:spitz"))
    await feed(env, cb(OTHER, "sv:complex"))
    await feed(env, cb(OTHER, "d:2026-12-05"))
    times = [b.callback_data for b in s.buttons(OTHER)]
    assert "t:10:00" not in times and "t:11:00" not in times and "t:13:00" in times


async def test_master_other_time_and_rebook(env, repo):
    _, _, s = env
    await book_spitz(env)
    bid = repo.of_client(CLIENT)[0]["id"]
    await feed(env, cb(MASTER, f"m:alt:{bid}"))
    assert repo.get(bid)["status"] == "moved"
    assert s.buttons(CLIENT)[0].callback_data == f"re:{bid}"
    await feed(env, cb(CLIENT, f"re:{bid}"))
    await feed(env, cb(CLIENT, "d:2026-12-05"))
    await feed(env, cb(CLIENT, "t:15:00"))
    assert "Особенности" in s.last_text(CLIENT)  # кличку повторно не спрашиваем
    await feed(env, cb(CLIENT, "skip"))
    await feed(env, cb(CLIENT, "ok"))
    rows = repo.of_client(CLIENT)
    assert [r["status"] for r in rows] == ["cancelled", "pending"] and rows[1]["start"].endswith("15:00")


async def test_reminder_day_before_and_followup(env, cfg, repo):
    dp, bot, s = env
    await book_spitz(env)
    bid = repo.of_client(CLIENT)[0]["id"]
    await feed(env, cb(MASTER, f"m:ok:{bid}"))
    assert await ops.tick(bot, cfg, repo, NOW) == 0  # 12:00 - ещё рано
    assert await ops.tick(bot, cfg, repo, NOW.replace(hour=18)) == 1
    assert "завтра в 11:00" in s.last_text(CLIENT)
    assert await ops.tick(bot, cfg, repo, NOW.replace(hour=19)) == 0  # не дублируем
    after = dt.datetime(2026, 12, 5, 14, 0)
    await ops.tick(bot, cfg, repo, after)
    assert repo.get(bid)["status"] == "done"
    assert await ops.tick(bot, cfg, repo, after + dt.timedelta(weeks=6)) == 1
    assert "Пора на стрижку" in s.last_text(CLIENT) and "6 недель" in s.last_text(CLIENT)
    assert s.buttons(CLIENT)[0].callback_data == f"re:{bid}"


async def test_busy_autoreply(env, cfg, repo):
    _, _, s = env
    await feed(env, msg(MASTER, "/busy"))
    assert repo.busy()
    await feed(env, msg(OTHER, "Здравствуйте, можно завтра?"))
    assert "Мастер сейчас на стрижке, ответит до 18:00" in s.last_text(OTHER)
    assert "можно завтра" in s.last_text(MASTER)
    await feed(env, msg(MASTER, "/busy"))
    assert not repo.busy()


async def test_autoreply_during_booked_slot(env, cfg, repo):
    _, _, s = env
    repo.add_booking(client_id=999, size="s", service="complex", start="2026-12-04 11:30", minutes=120, status="confirmed")
    await feed(env, msg(OTHER, "сколько стоит?"))
    assert "на стрижке, ответит до 13:30" in s.last_text(OTHER)


async def test_week_and_block(env, cfg, repo):
    _, _, s = env
    await book_spitz(env)
    await feed(env, msg(MASTER, "/week"))
    assert "11:00 Буся" in s.last_text(MASTER) and "ждёт" in s.last_text(MASTER)
    await feed(env, msg(MASTER, "/block"))
    await feed(env, cb(MASTER, "blk:2026-12-09"))
    assert repo.is_blocked(dt.date(2026, 12, 9))
    await feed(env, cb(CLIENT, "bk:spitz"))
    await feed(env, cb(CLIENT, "sv:complex"))
    assert "d:2026-12-09" not in [b.callback_data for b in s.buttons(CLIENT)]


async def test_client_cannot_use_master_buttons(env, repo):
    await book_spitz(env)
    bid = repo.of_client(CLIENT)[0]["id"]
    await feed(env, cb(OTHER, f"m:ok:{bid}"))
    assert repo.get(bid)["status"] == "pending"


async def test_demo_commands(env, cfg, repo):
    _, _, s = env
    await feed(env, msg(OTHER, "/demo_admin"))
    assert OTHER in cfg.master_ids
    await feed(env, msg(OTHER, "/demo_admin"))
    await book_spitz(env)
    await feed(env, msg(CLIENT, "/demo_tomorrow"))
    assert "завтра в 11:00" in s.last_text(CLIENT)
    await feed(env, msg(CLIENT, "/demo_6weeks"))
    assert "Пора на стрижку" in s.last_text(CLIENT)
    await feed(env, msg(CLIENT, "/demo_reset"))
    assert repo.of_client(CLIENT) == []
