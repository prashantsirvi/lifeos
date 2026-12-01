from __future__ import annotations

from dataclasses import dataclass, field
from datetime import date, datetime


@dataclass
class Metric:
    """A calculated value with an explicit formula. value is None when data is insufficient."""

    key: str
    label: str
    value: float | int | None
    display: str
    formula: str
    observation: str


@dataclass
class MilestoneView:
    id: int
    title: str
    due_date: date | None
    completed: bool
    sort_order: int


@dataclass
class GoalView:
    id: int
    name: str
    description: str
    why_it_matters: str
    category: str
    horizon: str
    status: str
    deadline: date | None
    skills: list[str]
    milestones: list[MilestoneView]
    progress: Metric
    open_task_count: int = 0


@dataclass
class TaskView:
    id: int
    title: str
    notes: str
    status: str
    priority: str
    category: str
    due_date: date | None
    recurrence: str
    postponed_count: int
    goal_id: int | None
    goal_name: str | None
    created_at: datetime
    completed_at: datetime | None
    overdue: bool = False


@dataclass
class HabitView:
    id: int
    name: str
    description: str
    cadence: str
    active: bool
    goal_id: int | None
    goal_name: str | None
    checked_today: bool
    streak: Metric
    consistency: Metric


@dataclass
class FocusView:
    id: int
    status: str
    planned_minutes: int
    interruption_count: int
    started_at: datetime
    ended_at: datetime | None
    elapsed_minutes: float
    task_id: int | None
    goal_id: int | None
    task_title: str | None = None
    goal_name: str | None = None


@dataclass
class TimelineView:
    id: int
    occurred_on: date
    title: str
    body: str
    kind: str
    source: str
    goal_id: int | None
    goal_name: str | None = None


@dataclass
class DashboardSnapshot:
    timezone: str
    today: date
    open_tasks: list[TaskView]
    overdue_tasks: list[TaskView]
    habits_due: list[HabitView]
    active_goals: list[GoalView]
    running_focus: FocusView | None
    task_completion: Metric
    habit_consistency: Metric
    focus_today: Metric
    recent_timeline: list[TimelineView] = field(default_factory=list)
