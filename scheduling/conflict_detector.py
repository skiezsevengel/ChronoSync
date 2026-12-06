"""ConflictDetector utility for identifying overlapping schedules."""

from __future__ import annotations

from .enums import ScheduleStatus
from .schedule import Schedule
from .utils.date_helpers import intervals_overlap


class ConflictDetector:
    """Detects time-interval overlaps between Schedule objects."""

    @staticmethod
    def detect_overlap(schedule1: Schedule, schedule2: Schedule) -> bool:
        """Determine whether two active schedules overlap in time.

        Cancelled schedules are ignored and never trigger a conflict.
        """
        if not isinstance(schedule1, Schedule) or not isinstance(schedule2, Schedule):
            raise TypeError("detect_overlap requires two Schedule instances.")

        if (
            schedule1.status == ScheduleStatus.CANCELLED
            or schedule2.status == ScheduleStatus.CANCELLED
        ):
            return False

        return intervals_overlap(
            schedule1.start_date,
            schedule1.end_date,
            schedule2.start_date,
            schedule2.end_date,
        )

    def check_conflict(
        self, schedule: Schedule, existing_schedules: list[Schedule] | None = None
    ) -> list[Schedule]:
        """Find all existing schedules that overlap with `schedule`."""
        if not isinstance(schedule, Schedule):
            raise TypeError("schedule must be a Schedule instance.")

        if not existing_schedules:
            return []

        return [
            existing
            for existing in existing_schedules
            if existing.schedule_id != schedule.schedule_id
            and self.detect_overlap(schedule, existing)
        ]

    def has_conflict(
        self, schedule: Schedule, existing_schedules: list[Schedule] | None = None
    ) -> bool:
        """Return True if at least one active schedule conflicts with `schedule`."""
        return len(self.check_conflict(schedule, existing_schedules)) > 0
