from datetime import date, datetime

import pytest

from voice_agent.tools.appointments import AppointmentStore, make_tools, spoken_time

MONDAY = date(2030, 1, 7)
SUNDAY = date(2030, 1, 6)


@pytest.fixture
def store(tmp_path):
    return AppointmentStore(tmp_path / "a.db", now=lambda: datetime(2030, 1, 1, 8, 0))


def at(day: date, hh: int, mm: int = 0) -> datetime:
    return datetime(day.year, day.month, day.day, hh, mm)


def test_open_day_has_sixteen_half_hour_slots(store):
    slots = store.open_slots(MONDAY)
    assert len(slots) == 16
    assert slots[0] == at(MONDAY, 9) and slots[-1] == at(MONDAY, 16, 30)


def test_closed_day_has_no_slots_and_next_open_day_is_monday(store):
    assert store.open_slots(SUNDAY) == []
    assert store.next_open_day(SUNDAY) == MONDAY


def test_booked_slot_is_no_longer_open(store):
    assert store.book(at(MONDAY, 10), "Asha", "9876543210").ok
    assert at(MONDAY, 10) not in store.open_slots(MONDAY)


def test_double_booking_fails(store):
    assert store.book(at(MONDAY, 10), "Asha", "9876543210").ok
    second = store.book(at(MONDAY, 10), "Ravi", "9123456780")
    assert not second.ok and "taken" in second.message


@pytest.mark.parametrize(
    "slot, reason",
    [
        (at(SUNDAY, 10), "closed"),
        (at(MONDAY, 10, 15), "every 30 minutes"),
        (at(MONDAY, 17), "every 30 minutes"),
        (at(date(2029, 12, 31), 10), "passed"),
    ],
)
def test_invalid_slots_are_rejected(store, slot, reason):
    result = store.book(slot, "Asha", "9876543210")
    assert not result.ok and reason in result.message


def test_bookings_persist_across_instances(tmp_path):
    path = tmp_path / "a.db"
    AppointmentStore(path).book(at(MONDAY, 11), "Asha", "9876543210")
    assert at(MONDAY, 11) not in AppointmentStore(path).open_slots(MONDAY)


class FakeParams:
    def __init__(self):
        self.result = None

    async def result_callback(self, result, **_):
        self.result = result


async def test_tool_lists_slots_in_spoken_format(store):
    list_open_slots, _ = make_tools(store)
    params = FakeParams()
    await list_open_slots(params, date=MONDAY.isoformat())
    assert params.result["open_slots"][0] == {"time": "09:00", "spoken": "nine AM"}


async def test_tool_reports_closed_day_with_next_open_day(store):
    list_open_slots, _ = make_tools(store)
    params = FakeParams()
    await list_open_slots(params, date=SUNDAY.isoformat())
    assert params.result == {"closed": True, "next_open_day": "2030-01-07", "weekday": "Monday"}


async def test_tool_booking_conflict_offers_alternatives(store):
    _, book_appointment = make_tools(store)
    first, second = FakeParams(), FakeParams()
    await book_appointment(first, MONDAY.isoformat(), "10:00", "Asha", "9876543210")
    await book_appointment(second, MONDAY.isoformat(), "10:00", "Ravi", "9123456780")
    assert first.result["booked"] is True
    assert second.result["booked"] is False
    assert {"time": "09:00", "spoken": "nine AM"} in second.result["other_open_slots"]


async def test_tool_rejects_bad_date_format(store):
    list_open_slots, _ = make_tools(store)
    params = FakeParams()
    await list_open_slots(params, date="next monday")
    assert "error" in params.result


def test_earlier_today_is_hidden_and_cannot_be_booked(tmp_path):
    store = AppointmentStore(tmp_path / "a.db", now=lambda: at(MONDAY, 13, 56))
    slots = store.open_slots(MONDAY)
    assert slots[0] == at(MONDAY, 14) and at(MONDAY, 10, 30) not in slots
    result = store.book(at(MONDAY, 10, 30), "Rohit", "7870852837")
    assert not result.ok and "passed" in result.message


def test_slot_starting_now_is_not_offered(tmp_path):
    store = AppointmentStore(tmp_path / "a.db", now=lambda: at(MONDAY, 14))
    assert store.open_slots(MONDAY)[0] == at(MONDAY, 14, 30)


async def test_no_slots_left_today_points_to_next_open_day(tmp_path):
    store = AppointmentStore(tmp_path / "a.db", now=lambda: at(MONDAY, 17))
    list_open_slots, _ = make_tools(store)
    params = FakeParams()
    await list_open_slots(params, date=MONDAY.isoformat())
    assert params.result["open_slots"] == [] and params.result["next_open_day"] == "2030-01-08"


@pytest.mark.parametrize(
    "hh, mm, spoken",
    [
        (9, 30, "nine thirty AM"),
        (12, 0, "twelve PM"),
        (13, 0, "one PM"),
        (16, 30, "four thirty PM"),
    ],
)
def test_spoken_time(hh, mm, spoken):
    assert spoken_time(at(MONDAY, hh, mm)) == spoken


def test_rejects_short_phone_number(tmp_path):
    store = AppointmentStore(tmp_path / "a.db", now=lambda: datetime(2026, 12, 7, 8, 0))
    result = store.book(datetime(2026, 12, 7, 10, 0), "Asha Rao", "7870")
    assert not result.ok
    assert "ten digits" in result.message
