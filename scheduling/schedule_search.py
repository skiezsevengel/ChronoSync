"""ScheduleSearch service for querying and filtering schedules."""

from __future__ import annotations

from datetime import date, datetime

from .enums import ScheduleStatus
from .schedule import Schedule
from .utils.date_helpers import normalize_to_date


class ScheduleSearch:
    """Provides date lookup, keyword search, and category/status filtering."""

    @staticmethod
    def search_by_date(
        target_date: date | datetime, schedules: list[Schedule]
    ) -> list[Schedule]:
        """Return schedules active on a specific calendar date."""
        query_day = normalize_to_date(target_date)
        return [
            sched
            for sched in schedules
            if sched.start_date.date() <= query_day <= sched.end_date.date()
        ]

    @staticmethod
    def filter_by_category(
        category: str, schedules: list[Schedule]
    ) -> list[Schedule]:
        """Filter schedules matching a category name (case-insensitive)."""
        if not isinstance(category, str):
            raise TypeError("category must be a string.")
        normalized = category.strip().lower()
        return [
            sched for sched in schedules if sched.category.strip().lower() == normalized
        ]

    @staticmethod
    def filter_by_status(
        status: ScheduleStatus, schedules: list[Schedule]
    ) -> list[Schedule]:
        """Filter schedules matching a specific `ScheduleStatus`."""
        if not isinstance(status, ScheduleStatus):
            raise TypeError("status must be a ScheduleStatus enum member.")
        return [sched for sched in schedules if sched.status == status]

    @staticmethod
    def search_by_keyword(
        keyword: str, schedules: list[Schedule]
    ) -> list[Schedule]:
        """Search schedules whose title or description contains `keyword` (case-insensitive)."""
        if not isinstance(keyword, str):
            raise TypeError("keyword must be a string.")
        needle = keyword.strip().lower()
        if not needle:
            return list(schedules)
        return [
            sched
            for sched in schedules
            if needle in sched.title.lower() or needle in sched.description.lower()
        ]
