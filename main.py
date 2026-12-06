"""main.py — Primary Phase 3 demonstration of ChronoSync class interactions and outputs."""

from datetime import date, datetime
from pathlib import Path
import tempfile

from scheduling import (
    RecurrenceType,
    RecurringSchedule,
    Schedule,
    ScheduleManager,
    ScheduleStatus,
    ScheduleStorage,
)


def main() -> None:
    """Run an end-to-end verification scenario exercising all ChronoSync modules."""
    print("=" * 68)
    print("CHRONOSYNC — PHASE 3 VERIFICATION & CLASS INTERACTION DEMO")
    print("=" * 68)

    with tempfile.TemporaryDirectory() as tmpdir:
        json_path = Path(tmpdir) / "schedules.json"
        csv_path = Path(tmpdir) / "schedules.csv"

        json_storage = ScheduleStorage(json_path, file_format="json")
        csv_storage = ScheduleStorage(csv_path, file_format="csv")
        manager = ScheduleManager(storage=json_storage)

        # 1. Create and register standard schedules
        s1 = Schedule.create_schedule(
            schedule_id=1,
            title="OOP Phase 3 Integration Review",
            description="Verify helpers, demos, and unit test suite.",
            start_date=datetime(2026, 12, 7, 9, 0),
            end_date=datetime(2026, 12, 7, 10, 30),
            category="Academic",
        )
        s2 = Schedule.create_schedule(
            schedule_id=2,
            title="Database Indexing Lab",
            description="B-tree and hash index benchmarks.",
            start_date=datetime(2026, 12, 7, 13, 0),
            end_date=datetime(2026, 12, 7, 14, 30),
            category="Academic",
        )
        s3 = Schedule.create_schedule(
            schedule_id=3,
            title="Evening Gym Session",
            description="Cardio and strength workout.",
            start_date=datetime(2026, 12, 8, 17, 0),
            end_date=datetime(2026, 12, 8, 18, 0),
            category="Personal",
        )

        manager.add_schedule(s1)
        manager.add_schedule(s2)
        manager.add_schedule(s3)

        # 2. Conflict Detection check
        overlapping = Schedule.create_schedule(
            schedule_id=4,
            title="Overlapping Sync Call",
            description="Conflicts with s1 (10:00 - 11:00).",
            start_date=datetime(2026, 12, 7, 10, 0),
            end_date=datetime(2026, 12, 7, 11, 0),
            category="Academic",
        )
        try:
            manager.add_schedule(overlapping)
        except ValueError as err:
            print(f"\n[1. ConflictDetector Blocked Overlap] {err}")

        # 3. Edit & Cancel lifecycle operations
        manager.update_schedule(2, title="Advanced Database Indexing Lab")
        manager.cancel_schedule(3)

        # 4. RecurringSchedule series expansion
        standup = RecurringSchedule(
            schedule_id=5,
            title="Group 4 Weekly Standup",
            description="Sprint progress check-in.",
            start_date=datetime(2026, 12, 9, 15, 0),
            end_date=datetime(2026, 12, 9, 15, 45),
            recurrence_type=RecurrenceType.WEEKLY,
            recurrence_interval=1,
            recurrence_end_date=date(2026, 12, 23),
            category="Academic",
        )
        generated = manager.add_recurring_series(standup)
        print(f"\n[2. RecurringSchedule Expanded] Added {len(generated)} weekly occurrences.")

        # 5. Formatted ASCII table output
        print("\n[3. Current Schedule Table]")
        print(manager.render_table())

        # 6. Search and Filter queries
        dec7 = manager.search_by_date(date(2026, 12, 7))
        active = manager.filter_by_status(ScheduleStatus.SCHEDULED)
        academic = manager.filter_by_category("academic")
        print(
            f"\n[4. ScheduleSearch Results] Dec 7 events={len(dec7)} | "
            f"Active={len(active)} | Academic={len(academic)}"
        )

        # 7. JSON and CSV round-trip persistence
        manager.save_to_storage(json_storage)
        manager.save_to_storage(csv_storage)

        reloaded_json = ScheduleManager(storage=json_storage).load_from_storage()
        reloaded_csv = ScheduleManager(storage=csv_storage).load_from_storage()
        assert reloaded_json == manager.get_schedules()
        assert reloaded_csv == manager.get_schedules()
        print(
            f"[5. ScheduleStorage Verified] JSON ({len(reloaded_json)} records) & "
            f"CSV ({len(reloaded_csv)} records) round-trip matched 100%."
        )


if __name__ == "__main__":
    main()
