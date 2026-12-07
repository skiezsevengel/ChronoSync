# ChronoSync — Scheduling Module

**Group 4 (Section DS2A)**  
**Members:** CALIMPON, Elsie Angela Tumampos • LOFRANCO, Seth Xaviery L. • MADORABLE, Iera Shane • OLE, Prince Argi R. • SOLLANO, Beatrice Mae M.

## Features

- Create, edit, and cancel events
- Conflict detection (warns when two events overlap)
- Recurring events (daily, weekly, monthly)
- Search by date
- Filter by category or status
- Save and load data from a file

## Classes

- `Event` - stores the details of an event
- `RecurringEvent` - inherits from `Event` and adds the repeat details
- `Schedule` - keeps the list of events and has the main methods

## Project Structure

```text
chronosync/
├── scheduling/
│   ├── __init__.py
│   ├── schedule.py
│   ├── recurring_schedule.py
│   ├── schedule_manager.py
│   ├── conflict_detector.py
│   ├── schedule_search.py
│   ├── schedule_storage.py
│   ├── enums/
│   │   ├── __init__.py
│   │   ├── recurrence_type.py
│   │   └── schedule_status.py
│   └── utils/
│       ├── __init__.py
│       ├── date_helpers.py
│       └── formatters.py
├── examples/
│   ├── __init__.py
│   └── demo_recurring_and_conflicts.py
├── tests/
│   ├── __init__.py
│   └── test_chronosync.py
├── main.py
└── README.md
```

## Running Demos & Unit Tests

```bash
# Run primary end-to-end verification demo
python main.py

# Run recurrence & conflict edge-case demo
python examples/demo_recurring_and_conflicts.py

# Run full unit test suite
python -m unittest discover -s tests -v
```
