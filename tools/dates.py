"""UTC time and calendar date operations."""

from datetime import date, datetime, timedelta, timezone
from typing import TypedDict


class UtcTime(TypedDict):
    timestamp: str


class CalendarDate(TypedDict):
    date: str


def current_utc_time() -> UtcTime:
    """Return the current UTC timestamp in ISO 8601 format to the second."""
    return {"timestamp": datetime.now(timezone.utc).isoformat(timespec="seconds")}


def add_days(start_date: date, days: int) -> CalendarDate:
    """Add signed calendar days to a date supplied as YYYY-MM-DD."""
    try:
        shifted = start_date + timedelta(days=days)
    except OverflowError as exc:
        raise ValueError("Result is outside the supported date range (years 1–9999)") from exc
    return {"date": shifted.isoformat()}
