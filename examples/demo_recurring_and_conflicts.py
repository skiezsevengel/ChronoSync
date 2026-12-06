"""Focused demonstration of RecurringSchedule patterns and ConflictDetector edge cases."""

from datetime import date, datetime
from pathlib import Path
import sys

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from scheduling import (
    ConflictDetector,
    RecurrenceType,
    RecurringSchedule,
    Schedule,
    ScheduleManager,
    format_schedule_table,
)


def run_demo() -> None:
    """Demonstrate monthly month-end clamping, adjacent non-overlapping events, and cancellation rules."""
    print("--- Demo: Monthly Recurrence & Conflict Edge Cases ---")

    # Monthly recurrence starting Jan 31 clamps cleanly to Feb 28 and Mar 31
    monthly_report = RecurringSchedule(
        schedule_id=9,
        title="Monthly Progress Audit",
        description="End-of-month deliverable review.",
        start_date=datetime(2026, 1, 31, 14, 0),
        end_date=datetime(2026, 1, 31, 15, 0),
        recurrence_type=RecurrenceType.MONTHLY,
        recurrence_interval=1,
        recurrence_end_date=date(2026, 3, 31),
        category="Work",
    )
    occurrences = monthly_report.generate_recurrence()
    print("\nGenerated Monthly Occurrences (Jan 31 -> Feb 28 -> Mar 31):")
    print(format_schedule_table(occurrences))

    # Adjacent events (10:00-11:00 and 11:00-12:00) do not overlap
    manager = ScheduleManager()
    first = Schedule.create_schedule(
        1, "Morning Briefing", "Team sync", datetime(2026, 12, 10, 10, 0), datetime(2026, 12, 10, 11, 0), "Work"
    )
    adjacent = Schedule.create_schedule(
        2, "Client Call", "Back-to-back session", datetime(2026, 12, 10, 11, 0), datetime(2026, 12, 10, 12, 0), "Work"
    )
    manager.add_schedule(first)
    manager.add_schedule(adjacent)

    # Cancelled schedule no longer blocks overlapping slot
    third = Schedule.create_schedule(
        3, "Replacement Workshop", "Takes cancelled slot", datetime(2026, 12, 10, 10, 15), datetime(2026, 12, 10, 10, 45), "Work"
    )
    detector = ConflictDetector()
    print("\nConflict before cancellation:", detector.has_conflict(third, manager.get_schedules()))
    manager.cancel_schedule(1)
    print("Conflict after cancellation:", detector.has_conflict(third, manager.get_schedules()))
    manager.add_schedule(third)
    print("Successfully scheduled replacement event after cancelling conflicting event.")


if __name__ == "__main__":
    run_demo()
