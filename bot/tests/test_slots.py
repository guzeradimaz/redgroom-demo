import datetime as dt

from redgroom_bot.slots import free_days, free_slots, minutes_for

SAT = dt.date(2026, 12, 5)
SUN = dt.date(2026, 12, 6)


def test_schedule_and_duration(cfg, repo):
    m = minutes_for(cfg, "complex", "s")
    assert m == 120
    slots = free_slots(cfg, repo, SAT, m)
    assert slots[0] == "10:00" and slots[-1] == "17:00"
    assert free_slots(cfg, repo, SUN, m) == []  # воскресенье выходной


def test_booking_blocks_overlap(cfg, repo):
    repo.add_booking(client_id=1, size="s", service="complex", start="2026-12-05 12:00", minutes=120, status="confirmed")
    slots = free_slots(cfg, repo, SAT, 120)
    assert "10:00" in slots and "10:30" not in slots and "13:30" not in slots and "14:00" in slots


def test_today_respects_lead_time(cfg, repo):
    slots = free_slots(cfg, repo, dt.date(2026, 12, 4), 60)
    assert slots[0] == "13:00"


def test_blocked_day_hidden(cfg, repo):
    repo.toggle_block(SAT)
    assert SAT not in free_days(cfg, repo, 120)
    repo.toggle_block(SAT)
    assert SAT in free_days(cfg, repo, 120)


def test_public_data_in_sync():
    from redgroom_bot.sync_public import OUT, render
    assert OUT.read_text(encoding="utf-8") == render(), "запустите python -m redgroom_bot.sync_public"
