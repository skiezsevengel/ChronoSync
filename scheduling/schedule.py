"""Core Schedule entity definition for ChronoSync."""

from __future__ import annotations

from datetime import datetime, timedelta
from typing import Any

from .enums import ScheduleStatus
from .utils.date_helpers import parse_iso_datetime, validate_date_range
from .utils.formatters import format_schedule_summary


class Schedule:
    """Represents a single scheduled event with encapsulated attributes and lifecycle methods.

    Attributes:
        _schedule_id (int): Unique numeric identifier for the schedule.
        _title (str): Short title of the event.
        _description (str): Detailed event description.
        _start_date (datetime): Event start date and time.
        _end_date (datetime): Event end date and time.
        _category (str): Event category label (e.g., 'Work', 'Academic', 'Personal').
        _status (ScheduleStatus): Current status (SCHEDULED or CANCELLED).
    """

    def __init__(
        self,
        schedule_id: int,
        title: str,
        description: str,
        start_date: datetime,
        end_date: datetime,
        category: str = "General",
        status: ScheduleStatus = ScheduleStatus.SCHEDULED,
    ) -> None:
        """Initialize a Schedule instance with validated dates and metadata."""
        if not isinstance(schedule_id, int) or isinstance(schedule_id, bool) or schedule_id <= 0:
            raise ValueError("schedule_id must be a positive integer.")
        if not isinstance(title, str) or not title.strip():
            raise ValueError("title cannot be empty.")
        validate_date_range(start_date, end_date)
        if not isinstance(status, ScheduleStatus):
            raise TypeError("status must be an instance of ScheduleStatus.")

        self._schedule_id: int = schedule_id
        self._title: str = title.strip()
        self._description: str = description.strip() if description else ""
        self._start_date: datetime = start_date
        self._end_date: datetime = end_date
        self._category: str = category.strip() if category and category.strip() else "General"
        self._status: ScheduleStatus = status

    @property
    def schedule_id(self) -> int:
        """int: Unique identifier of the schedule."""
        return self._schedule_id

    @property
    def title(self) -> str:
        """str: Title of the schedule."""
        return self._title

    @property
    def description(self) -> str:
        """str: Description of the schedule."""
        return self._description

    @property
    def start_date(self) -> datetime:
        """datetime: Start date and time of the schedule."""
        return self._start_date

    @property
    def end_date(self) -> datetime:
        """datetime: End date and time of the schedule."""
        return self._end_date

    @property
    def category(self) -> str:
        """str: Category label of the schedule."""
        return self._category

    @property
    def status(self) -> ScheduleStatus:
        """ScheduleStatus: Current status of the schedule."""
        return self._status

    @property
    def duration(self) -> timedelta:
        """timedelta: Total elapsed duration between start_date and end_date."""
        return self._end_date - self._start_date

    @property
    def is_active(self) -> bool:
        """bool: True when status is SCHEDULED."""
        return self._status == ScheduleStatus.SCHEDULED

    @classmethod
    def create_schedule(
        cls,
        schedule_id: int,
        title: str,
        description: str,
        start_date: datetime,
        end_date: datetime,
        category: str = "General",
    ) -> Schedule:
        """Factory helper to create a new active Schedule instance."""
        return cls(
            schedule_id=schedule_id,
            title=title,
            description=description,
            start_date=start_date,
            end_date=end_date,
            category=category,
            status=ScheduleStatus.SCHEDULED,
        )

    def edit_schedule(
        self,
        title: str | None = None,
        description: str | None = None,
        start_date: datetime | None = None,
        end_date: datetime | None = None,
        category: str | None = None,
    ) -> None:
        """Update mutable fields of an existing schedule while preserving date validity."""
        new_start = start_date if start_date is not None else self._start_date
        new_end = end_date if end_date is not None else self._end_date
        validate_date_range(new_start, new_end)

        if title is not None:
            if not isinstance(title, str) or not title.strip():
                raise ValueError("title cannot be empty.")
            self._title = title.strip()
        if description is not None:
            self._description = description.strip()
        if category is not None and category.strip():
            self._category = category.strip()

        self._start_date = new_start
        self._end_date = new_end

    def cancel_schedule(self) -> None:
        """Mark the schedule status as CANCELLED."""
        self._status = ScheduleStatus.CANCELLED

    def summary(self) -> str:
        """Return a formatted single-line summary string."""
        return format_schedule_summary(self)

    def to_dict(self) -> dict[str, Any]:
        """Serialize the schedule into a JSON/CSV-compatible dictionary."""
        return {
            "type": self.__class__.__name__,
            "schedule_id": self._schedule_id,
            "title": self._title,
            "description": self._description,
            "start_date": self._start_date.isoformat(),
            "end_date": self._end_date.isoformat(),
            "category": self._category,
            "status": self._status.value,
        }

    @classmethod
    def from_dict(cls, data: dict[str, Any]) -> Schedule:
        """Reconstruct a Schedule (or RecurringSchedule) from serialized dictionary data."""
        status_val = ScheduleStatus.from_str(str(data.get("status", "SCHEDULED")))
        if data.get("type") == "RecurringSchedule" and data.get("recurrence_type"):
            from .enums import RecurrenceType
            from .recurring_schedule import RecurringSchedule

            rec_end = parse_iso_datetime(str(data["recurrence_end_date"])).date()
            return RecurringSchedule(
                schedule_id=int(data["schedule_id"]),
                title=str(data["title"]),
                description=str(data.get("description", "")),
                start_date=parse_iso_datetime(str(data["start_date"])),
                end_date=parse_iso_datetime(str(data["end_date"])),
                category=str(data.get("category", "General")),
                status=status_val,
                recurrence_type=RecurrenceType.from_str(str(data["recurrence_type"])),
                recurrence_interval=int(data.get("recurrence_interval", 1)),
                recurrence_end_date=rec_end,
            )

        return cls(
            schedule_id=int(data["schedule_id"]),
            title=str(data["title"]),
            description=str(data.get("description", "")),
            start_date=parse_iso_datetime(str(data["start_date"])),
            end_date=parse_iso_datetime(str(data["end_date"])),
            category=str(data.get("category", "General")),
            status=status_val,
        )

    def __repr__(self) -> str:
        """Return a developer-friendly string representation of the Schedule."""
        return (
            f"Schedule(id={self._schedule_id}, title='{self._title}', "
            f"start='{self._start_date.strftime('%Y-%m-%d %H:%M')}', "
            f"end='{self._end_date.strftime('%Y-%m-%d %H:%M')}', "
            f"category='{self._category}', status={self._status.value})"
        )

    def __eq__(self, other: object) -> bool:
        """Compare two Schedule instances by ID and core attributes."""
        if not isinstance(other, Schedule):
            return False
        return (
            self._schedule_id == other._schedule_id
            and self._title == other._title
            and self._description == other._description
            and self._start_date == other._start_date
            and self._end_date == other._end_date
            and self._category == other._category
            and self._status == other._status
        )
