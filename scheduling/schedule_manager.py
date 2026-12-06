"""ScheduleManager coordinator managing schedules, conflicts, search, and persistence."""

from __future__ import annotations

from datetime import date, datetime

from .conflict_detector import ConflictDetector
from .enums import ScheduleStatus
from .recurring_schedule import RecurringSchedule
from .schedule import Schedule
from .schedule_search import ScheduleSearch
from .schedule_storage import ScheduleStorage
from .utils.formatters import format_schedule_table


class ScheduleManager:
    """Central coordinator for managing Schedule objects and related services.

    Attributes:
        _schedules (list[Schedule]): Encapsulated list of managed schedules.
        _conflict_detector (ConflictDetector): Dependency for detecting time overlaps.
        _search_service (ScheduleSearch): Dependency for searching and filtering schedules.
        _storage (ScheduleStorage | None): Optional storage backend for saving/loading data.
    """

    def __init__(self, storage: ScheduleStorage | None = None) -> None:
        """Initialize the ScheduleManager with an empty schedule list and helper services."""
        self._schedules: list[Schedule] = []
        self._conflict_detector: ConflictDetector = ConflictDetector()
        self._search_service: ScheduleSearch = ScheduleSearch()
        self._storage: ScheduleStorage | None = storage

    def add_schedule(self, schedule: Schedule, allow_conflicts: bool = False) -> list[Schedule]:
        """Add a new schedule after checking for duplicate IDs and time overlaps."""
        if not isinstance(schedule, Schedule):
            raise TypeError("schedule must be a Schedule instance.")

        if any(s.schedule_id == schedule.schedule_id for s in self._schedules):
            raise ValueError(f"Schedule with ID {schedule.schedule_id} already exists.")

        conflicts = self._conflict_detector.check_conflict(schedule, self._schedules)
        if conflicts and not allow_conflicts:
            conflict_titles = ", ".join(c.title for c in conflicts)
            raise ValueError(
                f"Schedule '{schedule.title}' conflicts with existing schedule(s): {conflict_titles}"
            )

        self._schedules.append(schedule)
        return conflicts

    def add_recurring_series(
        self, recurring: RecurringSchedule, allow_conflicts: bool = False
    ) -> list[Schedule]:
        """Expand a `RecurringSchedule` into concrete occurrences and register each one."""
        if not isinstance(recurring, RecurringSchedule):
            raise TypeError("recurring must be a RecurringSchedule instance.")
        occurrences = recurring.generate_recurrence()
        for occ in occurrences:
            self.add_schedule(occ, allow_conflicts=allow_conflicts)
        return occurrences

    def update_schedule(
        self,
        schedule_id: int,
        title: str | None = None,
        description: str | None = None,
        start_date: datetime | None = None,
        end_date: datetime | None = None,
        category: str | None = None,
        allow_conflicts: bool = False,
    ) -> Schedule:
        """Update an existing schedule by ID and roll back if a conflict occurs."""
        target = self._find_by_id(schedule_id)
        prev_state = (
            target.title,
            target.description,
            target.start_date,
            target.end_date,
            target.category,
        )

        target.edit_schedule(
            title=title,
            description=description,
            start_date=start_date,
            end_date=end_date,
            category=category,
        )

        conflicts = self._conflict_detector.check_conflict(target, self._schedules)
        if conflicts and not allow_conflicts:
            target.edit_schedule(
                title=prev_state[0],
                description=prev_state[1],
                start_date=prev_state[2],
                end_date=prev_state[3],
                category=prev_state[4],
            )
            conflict_titles = ", ".join(c.title for c in conflicts)
            raise ValueError(
                f"Updated schedule '{target.title}' conflicts with: {conflict_titles}"
            )

        return target

    def cancel_schedule(self, schedule_id: int) -> Schedule:
        """Cancel an existing schedule by ID without deleting its record."""
        target = self._find_by_id(schedule_id)
        target.cancel_schedule()
        return target

    def delete_schedule(self, schedule_id: int) -> bool:
        """Remove a schedule from the manager by its ID."""
        for idx, sched in enumerate(self._schedules):
            if sched.schedule_id == schedule_id:
                del self._schedules[idx]
                return True
        return False

    def get_schedule(self, schedule_id: int) -> Schedule:
        """Retrieve a single schedule by ID or raise KeyError."""
        return self._find_by_id(schedule_id)

    def get_schedules(self, sort_by_start: bool = False) -> list[Schedule]:
        """Return a shallow copy of all managed schedules, optionally sorted chronologically."""
        items = list(self._schedules)
        if sort_by_start:
            items.sort(key=lambda s: s.start_date)
        return items

    def search_by_date(self, target_date: date | datetime) -> list[Schedule]:
        """Delegate date lookup to `ScheduleSearch`."""
        return self._search_service.search_by_date(target_date, self._schedules)

    def filter_by_category(self, category: str) -> list[Schedule]:
        """Delegate category filtering to `ScheduleSearch`."""
        return self._search_service.filter_by_category(category, self._schedules)

    def filter_by_status(self, status: ScheduleStatus) -> list[Schedule]:
        """Delegate status filtering to `ScheduleSearch`."""
        return self._search_service.filter_by_status(status, self._schedules)

    def search_by_keyword(self, keyword: str) -> list[Schedule]:
        """Delegate keyword search to `ScheduleSearch`."""
        return self._search_service.search_by_keyword(keyword, self._schedules)

    def save_to_storage(self, storage: ScheduleStorage | None = None) -> None:
        """Persist current schedules using the configured or passed `ScheduleStorage`."""
        target_storage = storage or self._storage
        if target_storage is None:
            raise ValueError("No ScheduleStorage configured.")
        target_storage.save_data(self._schedules)

    def load_from_storage(self, storage: ScheduleStorage | None = None) -> list[Schedule]:
        """Load schedules from `ScheduleStorage` into the manager."""
        target_storage = storage or self._storage
        if target_storage is None:
            raise ValueError("No ScheduleStorage configured.")
        self._schedules = target_storage.load_data()
        return self.get_schedules()

    def render_table(self, sort_by_start: bool = True) -> str:
        """Render all managed schedules as a formatted ASCII table."""
        return format_schedule_table(self.get_schedules(sort_by_start=sort_by_start))

    def __len__(self) -> int:
        """Return the number of managed schedules."""
        return len(self._schedules)

    def _find_by_id(self, schedule_id: int) -> Schedule:
        """Locate a schedule by ID or raise KeyError."""
        for sched in self._schedules:
            if sched.schedule_id == schedule_id:
                return sched
        raise KeyError(f"Schedule with ID {schedule_id} not found.")
