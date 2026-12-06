"""RecurringSchedule subclass supporting daily, weekly, and monthly repetition."""

from __future__ import annotations

from datetime import date, datetime, timedelta
from typing import Any

from .enums import RecurrenceType, ScheduleStatus
from .schedule import Schedule
from .utils.date_helpers import add_months, normalize_to_date


class RecurringSchedule(Schedule):
    """Extends Schedule with recurrence rules and occurrence generation.

    Attributes:
        _recurrence_type (RecurrenceType): Frequency unit (DAILY, WEEKLY, MONTHLY).
        _recurrence_interval (int): Step count between occurrences (e.g., every 1 week).
        _recurrence_end_date (date): Inclusive end date for generating occurrences.
    """

    def __init__(
        self,
        schedule_id: int,
        title: str,
        description: str,
        start_date: datetime,
        end_date: datetime,
        recurrence_type: RecurrenceType,
        recurrence_interval: int,
        recurrence_end_date: date,
        category: str = "General",
        status: ScheduleStatus = ScheduleStatus.SCHEDULED,
    ) -> None:
        """Initialize a RecurringSchedule instance."""
        super().__init__(
            schedule_id=schedule_id,
            title=title,
            description=description,
            start_date=start_date,
            end_date=end_date,
            category=category,
            status=status,
        )
        self._recurrence_type: RecurrenceType = RecurrenceType.DAILY
        self._recurrence_interval: int = 1
        self._recurrence_end_date: date = start_date.date()
        self.set_recurrence(recurrence_type, recurrence_interval, recurrence_end_date)

    @property
    def recurrence_type(self) -> RecurrenceType:
        """RecurrenceType: Frequency pattern of recurrence."""
        return self._recurrence_type

    @property
    def recurrence_interval(self) -> int:
        """int: Step interval between recurring occurrences."""
        return self._recurrence_interval

    @property
    def recurrence_end_date(self) -> date:
        """date: Inclusive cutoff date for generating occurrences."""
        return self._recurrence_end_date

    def set_recurrence(
        self,
        recurrence_type: RecurrenceType,
        recurrence_interval: int,
        recurrence_end_date: date,
    ) -> None:
        """Configure or update recurrence parameters with validation."""
        if not isinstance(recurrence_type, RecurrenceType):
            raise TypeError("recurrence_type must be a RecurrenceType enum value.")
        if (
            not isinstance(recurrence_interval, int)
            or isinstance(recurrence_interval, bool)
            or recurrence_interval < 1
        ):
            raise ValueError("recurrence_interval must be an integer >= 1.")

        normalized_end = normalize_to_date(recurrence_end_date)
        if normalized_end < self._start_date.date():
            raise ValueError("recurrence_end_date cannot be earlier than start_date.")

        self._recurrence_type = recurrence_type
        self._recurrence_interval = recurrence_interval
        self._recurrence_end_date = normalized_end

    def _compute_occurrence_start(self, step: int) -> datetime:
        """Calculate the start datetime for the `step`-th occurrence (0-indexed)."""
        offset = step * self._recurrence_interval
        if self._recurrence_type == RecurrenceType.DAILY:
            return self._start_date + timedelta(days=offset)
        if self._recurrence_type == RecurrenceType.WEEKLY:
            return self._start_date + timedelta(weeks=offset)
        return add_months(self._start_date, offset)

    def generate_recurrence(self) -> list[Schedule]:
        """Generate concrete Schedule occurrences up to `_recurrence_end_date`."""
        occurrences: list[Schedule] = []
        event_duration = self.duration
        step = 0

        while True:
            occ_start = self._compute_occurrence_start(step)
            if occ_start.date() > self._recurrence_end_date:
                break

            occ_end = occ_start + event_duration
            occurrences.append(
                Schedule(
                    schedule_id=self._schedule_id * 100 + step + 1,
                    title=self._title,
                    description=self._description,
                    start_date=occ_start,
                    end_date=occ_end,
                    category=self._category,
                    status=self._status,
                )
            )
            step += 1

        return occurrences

    def to_dict(self) -> dict[str, Any]:
        """Serialize the RecurringSchedule including recurrence metadata."""
        base = super().to_dict()
        base.update(
            {
                "recurrence_type": self._recurrence_type.value,
                "recurrence_interval": self._recurrence_interval,
                "recurrence_end_date": self._recurrence_end_date.isoformat(),
            }
        )
        return base

    def __repr__(self) -> str:
        """Return a developer-friendly string representation of the RecurringSchedule."""
        return (
            f"RecurringSchedule(id={self._schedule_id}, title='{self._title}', "
            f"pattern={self._recurrence_type.value}/{self._recurrence_interval}, "
            f"until={self._recurrence_end_date.isoformat()}, status={self._status.value})"
        )
