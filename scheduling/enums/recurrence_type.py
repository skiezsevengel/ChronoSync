"""Enumeration defining supported recurrence intervals for schedules."""

from enum import Enum


class RecurrenceType(Enum):
    """Represents valid recurring patterns for a RecurringSchedule."""

    DAILY = "DAILY"
    WEEKLY = "WEEKLY"
    MONTHLY = "MONTHLY"

    @classmethod
    def from_str(cls, value: str) -> "RecurrenceType":
        """Parse a case-insensitive string into a RecurrenceType enum member."""
        if not isinstance(value, str) or not value.strip():
            raise ValueError("Recurrence type string must be non-empty.")
        try:
            return cls[value.strip().upper()]
        except KeyError as exc:
            valid = ", ".join(m.value for m in cls)
            raise ValueError(f"Invalid recurrence type '{value}'. Expected one of: {valid}.") from exc
