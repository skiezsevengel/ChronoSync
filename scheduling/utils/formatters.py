"""Presentation helper functions for rendering schedules in CLI demos and reports."""

from __future__ import annotations

from typing import TYPE_CHECKING, Sequence

from .date_helpers import format_time_range

if TYPE_CHECKING:
    from ..schedule import Schedule


def format_schedule_summary(schedule: "Schedule") -> str:
    """Return a single-line human-readable summary of a Schedule."""
    time_span = format_time_range(schedule.start_date, schedule.end_date)
    return (
        f"[#{schedule.schedule_id}] {schedule.title} ({schedule.category}) | "
        f"{time_span} | Status: {schedule.status.value}"
    )


def format_schedule_table(schedules: Sequence["Schedule"]) -> str:
    """Render a sequence of Schedule instances as an ASCII table."""
    if not schedules:
        return "(No schedules found)"

    headers = ("ID", "Title", "Category", "Time Window", "Status")
    rows = [
        (
            str(s.schedule_id),
            s.title,
            s.category,
            format_time_range(s.start_date, s.end_date),
            s.status.value,
        )
        for s in schedules
    ]

    widths = [
        max(len(headers[col]), *(len(row[col]) for row in rows))
        for col in range(len(headers))
    ]

    def fmt_row(vals: tuple[str, ...]) -> str:
        return " | ".join(val.ljust(widths[i]) for i, val in enumerate(vals))

    separator = "-+-".join("-" * w for w in widths)
    lines = [fmt_row(headers), separator] + [fmt_row(r) for r in rows]
    return "\n".join(lines)
