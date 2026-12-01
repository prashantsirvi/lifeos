from __future__ import annotations

from lifeos.core.context import LifeOSContext

TZ = "Asia/Kolkata"


def test_help_and_unknown(context: LifeOSContext) -> None:
    ok = context.commands.execute(context.owner_id, "help", timezone=TZ)
    assert ok.ok
    assert "task add" in ok.message
    bad = context.commands.execute(context.owner_id, "make coffee", timezone=TZ)
    assert bad.ok is False


def test_command_task_roundtrip(context: LifeOSContext) -> None:
    created = context.commands.execute(
        context.owner_id, 'task add "Finish lab 5" --priority high', timezone=TZ
    )
    assert created.ok
    listed = context.commands.execute(context.owner_id, "task list", timezone=TZ)
    assert "Finish lab 5" in listed.message
    task_id = context.tasks.list_tasks(context.owner_id, timezone=TZ)[0].id
    done = context.commands.execute(context.owner_id, f"task done {task_id}", timezone=TZ)
    assert done.ok
    types = [event.event_type for event in context.events.recent(20)]
    assert "COMMAND_EXECUTED" in types
    assert "TASK_COMPLETED" in types


def test_command_habit_and_timeline(context: LifeOSContext) -> None:
    context.commands.execute(context.owner_id, "habit add Meditate --daily", timezone=TZ)
    habit_id = context.habits.list_habits(context.owner_id, timezone=TZ)[0].id
    checked = context.commands.execute(context.owner_id, f"habit check {habit_id}", timezone=TZ)
    assert checked.ok
    stamped = context.commands.execute(
        context.owner_id, 'timeline add "Started college" --date 2026-08-01', timezone=TZ
    )
    assert stamped.ok
    entries = context.timeline.list_entries(context.owner_id)
    assert entries[0].title == "Started college"
