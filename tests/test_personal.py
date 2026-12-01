from __future__ import annotations

from datetime import timedelta

import pytest

from lifeos.core.clock import local_today
from lifeos.core.context import LifeOSContext
from lifeos.db.personal import HabitLog
from lifeos.services.parsing import ParseError

TZ = "Asia/Kolkata"


def test_goal_progress_from_milestones(context: LifeOSContext) -> None:
    goal = context.goals.create(context.owner_id, name="Learn Python", timezone=TZ)
    context.goals.add_milestone(context.owner_id, goal.id, "Syntax", timezone=TZ)
    context.goals.add_milestone(context.owner_id, goal.id, "Projects", timezone=TZ)
    updated = context.goals.get(context.owner_id, goal.id, timezone=TZ)
    assert updated.progress.value == 0
    context.goals.set_milestone(context.owner_id, goal.id, updated.milestones[0].id, completed=True, timezone=TZ)
    halfway = context.goals.get(context.owner_id, goal.id, timezone=TZ)
    assert halfway.progress.value == 0.5
    assert halfway.progress.display.startswith("1/2")


def test_goal_progress_from_tasks_when_no_milestones(context: LifeOSContext) -> None:
    goal = context.goals.create(context.owner_id, name="Career", timezone=TZ)
    context.tasks.create(context.owner_id, title="Resume", goal_id=goal.id, timezone=TZ)
    context.tasks.create(context.owner_id, title="Interview prep", goal_id=goal.id, timezone=TZ)
    view = context.goals.get(context.owner_id, goal.id, timezone=TZ)
    assert view.progress.value == 0
    tasks = context.tasks.list_tasks(context.owner_id, timezone=TZ, goal_id=goal.id)
    context.tasks.complete(context.owner_id, tasks[0].id, timezone=TZ)
    view = context.goals.get(context.owner_id, goal.id, timezone=TZ)
    assert view.progress.value == 0.5


def test_complete_goal_writes_timeline(context: LifeOSContext) -> None:
    goal = context.goals.create(context.owner_id, name="Ship LifeOS phase 1", timezone=TZ)
    context.goals.complete(context.owner_id, goal.id, timezone=TZ)
    titles = [entry.title for entry in context.timeline.list_entries(context.owner_id)]
    assert any("Ship LifeOS phase 1" in title for title in titles)


def test_task_postpone_and_delete(context: LifeOSContext) -> None:
    today = local_today(TZ)
    task = context.tasks.create(context.owner_id, title="Lab", due_date=today, timezone=TZ)
    moved = context.tasks.postpone(context.owner_id, task.id, timezone=TZ)
    assert moved.postponed_count == 1
    assert moved.due_date == today + timedelta(days=1)
    types = [event.event_type for event in context.events.recent(20)]
    assert "TASK_POSTPONED" in types
    context.tasks.delete(context.owner_id, task.id)
    remaining = context.tasks.list_tasks(context.owner_id, timezone=TZ, status="all")
    assert all(item.id != task.id for item in remaining)


def test_recurring_task_spawns_next(context: LifeOSContext) -> None:
    today = local_today(TZ)
    task = context.tasks.create(
        context.owner_id, title="Review notes", due_date=today, recurrence="daily", timezone=TZ
    )
    context.tasks.complete(context.owner_id, task.id, timezone=TZ)
    open_tasks = context.tasks.list_tasks(context.owner_id, timezone=TZ, status="open")
    spawned = [item for item in open_tasks if item.title == "Review notes"]
    assert len(spawned) == 1
    assert spawned[0].due_date == today + timedelta(days=1)


def test_habit_daily_streak(context: LifeOSContext) -> None:
    habit = context.habits.create(context.owner_id, name="Study", cadence="daily", timezone=TZ)
    today = local_today(TZ)
    with context.session_maker() as session:
        session.add(HabitLog(habit_id=habit.id, occurred_on=today - timedelta(days=2)))
        session.add(HabitLog(habit_id=habit.id, occurred_on=today - timedelta(days=1)))
        session.commit()
    context.habits.check(context.owner_id, habit.id, timezone=TZ)
    view = context.habits.get(context.owner_id, habit.id, timezone=TZ)
    assert view.checked_today is True
    assert view.streak.value == 3
    context.habits.check(context.owner_id, habit.id, timezone=TZ)
    again = context.habits.get(context.owner_id, habit.id, timezone=TZ)
    assert again.streak.value == 3


def test_focus_rejects_second_session(context: LifeOSContext) -> None:
    first = context.focus.start(context.owner_id, planned_minutes=25, timezone=TZ)
    assert first.status == "running"
    with pytest.raises(ParseError, match="already running"):
        context.focus.start(context.owner_id, timezone=TZ)
    stopped = context.focus.stop(context.owner_id, timezone=TZ)
    assert stopped.status == "completed"
    assert stopped.elapsed_minutes >= 0
    context.focus.start(context.owner_id, timezone=TZ)
    aborted = context.focus.stop(context.owner_id, timezone=TZ, aborted=True)
    assert aborted.status == "aborted"
