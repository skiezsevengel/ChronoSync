"""Date and time helper functions for ChronoSync."""

from __future__ import annotations

import calendar
from datetime import date, datetime


def validate_date_range(start_date: datetime, end_date: datetime) -> None:
    """Validate that `start_date` and `end_date` are datetimes with `end_date > start_date`.

    Args:
        start_date (datetime): Start timestamp.
        end_date (datetime): End timestamp.

    Raises:
        TypeError: If either value is not a `datetime` instance.
        ValueError: If `end_date` is not strictly after `start_date`.
    """
    if not isinstance(start_date, datetime) or not isinstance(end_date, datetime):
        raise TypeError("start_date and end_date must be datetime instances.")
    if end_date <= start_date:
        raise ValueError("end_date must be strictly after start_date.")


def intervals_overlap(
    start1: datetime, end1: datetime, start2: datetime, end2: datetime
) -> bool:
    """Return True if two half-open intervals [start1, end1) and [start2, end2) intersect.

    Adjacent intervals where `end1 == start2` or `end2 == start1` do NOT overlap.
    """
    validate_date_range(start1, end1)
    validate_date_range(start2, end2)
    return start1 < end2 and start2 < end1


def add_months(dt: datetime, months: int) -> datetime:
    """Advance a datetime by `months` calendar months, clamping to month-end if needed."""
    if not isinstance(dt, datetime):
        raise TypeError("dt must be a datetime instance.")
    if not isinstance(months, int):
        raise TypeError("months must be an integer.")
    month_index = dt.month - 1 + months
    year = dt.year + month_index // 12
    month = month_index % 12 + 1
    max_day = calendar.monthrange(year, month)[1]
    day = min(dt.day, max_day)
    return dt.replace(year=year, month=month, day=day)


def normalize_to_date(value: date | datetime) -> date:
    """Convert a `datetime` or `date` object into a `datetime.date` instance."""
    if isinstance(value, datetime):
        return value.date()
    if isinstance(value, date):
        return value
    raise TypeError("Expected a datetime.date or datetime.datetime instance.")


def parse_iso_datetime(value: str | datetime) -> datetime:
    """Parse an ISO-8601 string into a `datetime`, or return an existing `datetime`."""
    if isinstance(value, datetime):
        return value
    if not isinstance(value, str) or not value.strip():
        raise ValueError("Datetime string must be non-empty.")
    return datetime.fromisoformat(value.strip())


def format_datetime(dt: datetime, fmt: str = "%Y-%m-%d %H:%M") -> str:
    """Format a datetime using the provided strftime pattern."""
    return dt.strftime(fmt)


def format_time_range(start_date: datetime, end_date: datetime) -> str:
    """Format a start/end datetime pair as a compact human-readable range."""
    if start_date.date() == end_date.date():
        return f"{start_date.strftime('%Y-%m-%d %H:%M')} - {end_date.strftime('%H:%M')}"
    return f"{start_date.strftime('%Y-%m-%d %H:%M')} -> {end_date.strftime('%Y-%m-%d %H:%M')}"
