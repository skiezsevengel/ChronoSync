"""Comprehensive unit tests verifying all ChronoSync classes, helpers, and interactions."""

from datetime import date, datetime, timedelta
from pathlib import Path
import sys
import tempfile
import unittest

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from scheduling import (
    ConflictDetector,
    RecurrenceType,
    RecurringSchedule,
    Schedule,
    ScheduleManager,
    ScheduleSearch,
    ScheduleStatus,
    ScheduleStorage,
    format_schedule_summary,
    format_schedule_table,
)
from scheduling.utils import (
    add_months,
    format_time_range,
    intervals_overlap,
    normalize_to_date,
    parse_iso_datetime,
)


class TestHelpersAndEnums(unittest.TestCase):
    """Tests for enumerations and date/formatting helper utilities."""

    def test_enum_parsing_and_errors(self) -> None:
        self.assertEqual(RecurrenceType.from_str("weekly"), RecurrenceType.WEEKLY)
        self.assertEqual(ScheduleStatus.from_str("cancelled"), ScheduleStatus.CANCELLED)
        with self.assertRaises(ValueError):
            RecurrenceType.from_str("HOURLY")
        with self.assertRaises(ValueError):
            ScheduleStatus.from_str("PENDING")

    def test_date_helpers(self) -> None:
        s1 = datetime(2026, 12, 7, 9, 0)
        e1 = datetime(2026, 12, 7, 10, 0)
        s2 = datetime(2026, 12, 7, 10, 0)
        e2 = datetime(2026, 12, 7, 11, 0)
        self.assertFalse(intervals_overlap(s1, e1, s2, e2))
        self.assertTrue(intervals_overlap(s1, e2, datetime(2026, 12, 7, 9, 30), e1))

        clamped = add_months(datetime(2026, 1, 31, 8, 30), 1)
        self.assertEqual(clamped, datetime(2026, 2, 28, 8, 30))
        self.assertEqual(normalize_to_date(s1), date(2026, 12, 7))
        self.assertEqual(parse_iso_datetime("2026-12-07T09:00:00"), s1)
        self.assertEqual(format_time_range(s1, e1), "2026-12-07 09:00 - 10:00")


class TestScheduleAndRecurring(unittest.TestCase):
    """Tests for Schedule and RecurringSchedule models."""

    def test_schedule_crud_and_validation(self) -> None:
        sched = Schedule.create_schedule(
            1,
            "Sprint Planning",
            "Define tasks",
            datetime(2026, 12, 7, 9, 0),
            datetime(2026, 12, 7, 10, 30),
            "Work",
        )
        self.assertEqual(sched.duration, timedelta(minutes=90))
        self.assertTrue(sched.is_active)
        self.assertIn("Sprint Planning", format_schedule_summary(sched))

        sched.edit_schedule(title="Updated Planning", category="Academic")
        self.assertEqual(sched.title, "Updated Planning")
        self.assertEqual(sched.category, "Academic")

        sched.cancel_schedule()
        self.assertEqual(sched.status, ScheduleStatus.CANCELLED)
        self.assertFalse(sched.is_active)

        with self.assertRaises(ValueError):
            Schedule.create_schedule(
                2, "Bad Dates", "", datetime(2026, 12, 7, 10, 0), datetime(2026, 12, 7, 9, 0)
            )

    def test_recurring_schedule_generation(self) -> None:
        rec = RecurringSchedule(
            schedule_id=4,
            title="Daily Standup",
            description="15-min check-in",
            start_date=datetime(2026, 12, 1, 9, 0),
            end_date=datetime(2026, 12, 1, 9, 15),
            recurrence_type=RecurrenceType.DAILY,
            recurrence_interval=2,
            recurrence_end_date=date(2026, 12, 5),
            category="Work",
        )
        occs = rec.generate_recurrence()
        self.assertEqual(len(occs), 3)
        self.assertEqual([o.start_date.day for o in occs], [1, 3, 5])
        self.assertEqual([o.schedule_id for o in occs], [401, 402, 403])


class TestManagerDetectorSearchStorage(unittest.TestCase):
    """Integration tests across ScheduleManager, ConflictDetector, ScheduleSearch, and ScheduleStorage."""

    def setUp(self) -> None:
        self.manager = ScheduleManager()
        self.s1 = Schedule.create_schedule(
            1, "Lecture", "OOP class", datetime(2026, 12, 7, 9, 0), datetime(2026, 12, 7, 10, 30), "Academic"
        )
        self.s2 = Schedule.create_schedule(
            2, "Lunch", "Team lunch", datetime(2026, 12, 7, 12, 0), datetime(2026, 12, 7, 13, 0), "Personal"
        )
        self.manager.add_schedule(self.s1)
        self.manager.add_schedule(self.s2)

    def test_conflict_detection_and_rollback(self) -> None:
        conflict = Schedule.create_schedule(
            3, "Overlap", "Clashes with Lecture", datetime(2026, 12, 7, 10, 0), datetime(2026, 12, 7, 11, 0), "Work"
        )
        with self.assertRaises(ValueError):
            self.manager.add_schedule(conflict)

        # Updating s2 into s1's window must raise ValueError and roll back s2's state
        with self.assertRaises(ValueError):
            self.manager.update_schedule(
                2,
                title="Corrupted Title",
                start_date=datetime(2026, 12, 7, 9, 30),
                end_date=datetime(2026, 12, 7, 10, 0),
            )
        self.assertEqual(self.manager.get_schedule(2).title, "Lunch")
        self.assertEqual(self.manager.get_schedule(2).start_date, datetime(2026, 12, 7, 12, 0))

        # Cancelling s1 frees the time slot
        self.manager.cancel_schedule(1)
        self.manager.add_schedule(conflict)
        self.assertEqual(len(self.manager), 3)

    def test_search_and_filter(self) -> None:
        self.manager.cancel_schedule(2)
        self.assertEqual(len(self.manager.search_by_date(date(2026, 12, 7))), 2)
        self.assertEqual(len(self.manager.filter_by_category("academic")), 1)
        self.assertEqual(len(self.manager.filter_by_status(ScheduleStatus.SCHEDULED)), 1)
        self.assertEqual(len(self.manager.filter_by_status(ScheduleStatus.CANCELLED)), 1)
        self.assertEqual(len(self.manager.search_by_keyword("oop")), 1)
        self.assertIn("Lecture", format_schedule_table(self.manager.get_schedules()))

    def test_json_and_csv_storage_roundtrip(self) -> None:
        with tempfile.TemporaryDirectory() as tmpdir:
            json_store = ScheduleStorage(Path(tmpdir) / "out.json", file_format="json")
            csv_store = ScheduleStorage(Path(tmpdir) / "out.csv", file_format="csv")

            self.manager.save_to_storage(json_store)
            self.manager.save_to_storage(csv_store)

            loaded_json = ScheduleManager(storage=json_store).load_from_storage()
            loaded_csv = ScheduleManager(storage=csv_store).load_from_storage()

            self.assertEqual(loaded_json, self.manager.get_schedules())
            self.assertEqual(loaded_csv, self.manager.get_schedules())


if __name__ == "__main__":
    unittest.main(verbosity=2)
