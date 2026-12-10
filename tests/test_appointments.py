from datetime import date, datetime

import pytest

from voice_agent.tools.appointments import AppointmentStore, make_tools

MONDAY = date(2030, 1, 7)
SUNDAY = date(2030, 1, 6)


@pytest.fixture
def store(tmp_path):
    return AppointmentStore(tmp_path / "a.db", today=lambda: date(2030, 1, 1))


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
    assert store.book(at(MONDAY, 10), "Asha", "98765").ok
    assert at(MONDAY, 10) not in store.open_slots(MONDAY)


def test_double_booking_fails(store):
    assert store.book(at(MONDAY, 10), "Asha", "98765").ok
    second = store.book(at(MONDAY, 10), "Ravi", "12345")
    assert not second.ok and "taken" in second.message


@pytest.mark.parametrize(
    "slot, reason",
    [
        (at(SUNDAY, 10), "closed"),
        (at(MONDAY, 10, 15), "every 30 minutes"),
        (at(MONDAY, 17), "every 30 minutes"),
        (at(date(2029, 12, 31), 10), "past"),
    ],
)
def test_invalid_slots_are_rejected(store, slot, reason):
    result = store.book(slot, "Asha", "98765")
    assert not result.ok and reason in result.message


def test_bookings_persist_across_instances(tmp_path):
    path = tmp_path / "a.db"
    AppointmentStore(path).book(at(MONDAY, 11), "Asha", "98765")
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
    assert params.result["open_slots"][0] == "9:00 AM"


async def test_tool_reports_closed_day_with_next_open_day(store):
    list_open_slots, _ = make_tools(store)
    params = FakeParams()
    await list_open_slots(params, date=SUNDAY.isoformat())
    assert params.result == {"closed": True, "next_open_day": "2030-01-07", "weekday": "Monday"}


async def test_tool_booking_conflict_offers_alternatives(store):
    _, book_appointment = make_tools(store)
    first, second = FakeParams(), FakeParams()
    await book_appointment(first, MONDAY.isoformat(), "10:00", "Asha", "98765")
    await book_appointment(second, MONDAY.isoformat(), "10:00", "Ravi", "12345")
    assert first.result["booked"] is True
    assert second.result["booked"] is False and "9:00 AM" in second.result["other_open_slots"]


async def test_tool_rejects_bad_date_format(store):
    list_open_slots, _ = make_tools(store)
    params = FakeParams()
    await list_open_slots(params, date="next monday")
    assert "error" in params.result
