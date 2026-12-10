"""Example tools: a clinic receptionist that lists open slots and books them in SQLite."""

import sqlite3
from collections.abc import Callable
from dataclasses import dataclass
from datetime import date, datetime, time, timedelta
from pathlib import Path

from loguru import logger
from pipecat.services.llm_service import FunctionCallParams

OPEN_DAYS = {0, 1, 2, 3, 4, 5}  # Monday to Saturday
OPENS_AT = time(9, 0)
CLOSES_AT = time(17, 0)
SLOT_MINUTES = 30


@dataclass(frozen=True)
class BookingResult:
    ok: bool
    message: str


class AppointmentStore:
    def __init__(self, db_path: Path, today: Callable[[], date] = date.today):
        db_path.parent.mkdir(parents=True, exist_ok=True)
        self._db_path = db_path
        self._today = today
        with self._connect() as db:
            # The primary key on slot is what makes a double booking fail atomically.
            db.execute(
                "CREATE TABLE IF NOT EXISTS bookings ("
                " slot TEXT PRIMARY KEY, patient_name TEXT NOT NULL,"
                " phone TEXT NOT NULL, created_at TEXT NOT NULL)"
            )

    def _connect(self) -> sqlite3.Connection:
        return sqlite3.connect(self._db_path)

    @staticmethod
    def is_open(day: date) -> bool:
        return day.weekday() in OPEN_DAYS

    def next_open_day(self, after: date) -> date:
        day = after + timedelta(days=1)
        while not self.is_open(day):
            day += timedelta(days=1)
        return day

    @staticmethod
    def all_slots(day: date) -> list[datetime]:
        slots, current = [], datetime.combine(day, OPENS_AT)
        end = datetime.combine(day, CLOSES_AT)
        while current < end:
            slots.append(current)
            current += timedelta(minutes=SLOT_MINUTES)
        return slots

    def open_slots(self, day: date) -> list[datetime]:
        if not self.is_open(day) or day < self._today():
            return []
        with self._connect() as db:
            booked = {
                row[0]
                for row in db.execute(
                    "SELECT slot FROM bookings WHERE slot LIKE ?", (f"{day.isoformat()}%",)
                )
            }
        return [s for s in self.all_slots(day) if s.isoformat(timespec="minutes") not in booked]

    def book(self, slot: datetime, patient_name: str, phone: str) -> BookingResult:
        if not patient_name.strip() or not phone.strip():
            return BookingResult(False, "A patient name and phone number are both required.")
        if slot.date() < self._today():
            return BookingResult(False, "That date is in the past.")
        if not self.is_open(slot.date()):
            return BookingResult(False, "The clinic is closed that day.")
        if slot not in self.all_slots(slot.date()):
            return BookingResult(
                False, f"Appointments start every {SLOT_MINUTES} minutes from 9 AM to 4:30 PM."
            )
        try:
            with self._connect() as db:
                db.execute(
                    "INSERT INTO bookings VALUES (?, ?, ?, ?)",
                    (
                        slot.isoformat(timespec="minutes"),
                        patient_name.strip(),
                        phone.strip(),
                        datetime.now().isoformat(timespec="seconds"),
                    ),
                )
        except sqlite3.IntegrityError:
            return BookingResult(False, "That slot was just taken.")
        return BookingResult(True, "Booked.")


def _fmt(slot: datetime) -> str:
    return slot.strftime("%I:%M %p").lstrip("0")


def make_tools(store: AppointmentStore) -> list[Callable]:
    """Return the LLM tool functions bound to `store`. Pipecat reads their docstrings as schemas."""

    async def list_open_slots(params: FunctionCallParams, date: str):
        """List open appointment times on a date.

        Args:
            date: The date in YYYY-MM-DD format.
        """
        try:
            day = datetime.strptime(date, "%Y-%m-%d").date()
        except ValueError:
            await params.result_callback({"error": "Use the date format YYYY-MM-DD."})
            return
        if not store.is_open(day):
            nxt = store.next_open_day(day)
            await params.result_callback(
                {"closed": True, "next_open_day": nxt.isoformat(), "weekday": nxt.strftime("%A")}
            )
            return
        slots = store.open_slots(day)
        logger.info(f"Tool list_open_slots({date}) -> {len(slots)} open")
        await params.result_callback({"date": date, "open_slots": [_fmt(s) for s in slots]})

    async def book_appointment(
        params: FunctionCallParams, date: str, time: str, patient_name: str, phone: str
    ):
        """Book an appointment. Only call this after the caller has confirmed every detail aloud.

        Args:
            date: The date in YYYY-MM-DD format.
            time: The start time in 24-hour HH:MM format, for example 14:30.
            patient_name: The patient's full name.
            phone: The patient's phone number.
        """
        try:
            slot = datetime.strptime(f"{date} {time}", "%Y-%m-%d %H:%M")
        except ValueError:
            await params.result_callback({"error": "Use date YYYY-MM-DD and time HH:MM."})
            return
        result = store.book(slot, patient_name, phone)
        logger.info(f"Tool book_appointment({date} {time}) -> {result.message}")
        payload = {"booked": result.ok, "message": result.message}
        if not result.ok:
            payload["other_open_slots"] = [_fmt(s) for s in store.open_slots(slot.date())][:6]
        await params.result_callback(payload)

    return [list_open_slots, book_appointment]
