"""Enumeration defining lifecycle states of a schedule."""

from enum import Enum


class ScheduleStatus(Enum):
    """Represents the current status of a Schedule entry."""

    SCHEDULED = "SCHEDULED"
    CANCELLED = "CANCELLED"

    @classmethod
    def from_str(cls, value: str) -> "ScheduleStatus":
        """Parse a case-insensitive string into a ScheduleStatus enum member."""
        if not isinstance(value, str) or not value.strip():
            raise ValueError("Schedule status string must be non-empty.")
        try:
            return cls[value.strip().upper()]
        except KeyError as exc:
            valid = ", ".join(m.value for m in cls)
            raise ValueError(f"Invalid schedule status '{value}'. Expected one of: {valid}.") from exc
