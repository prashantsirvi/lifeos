from __future__ import annotations

from sqlalchemy.orm import Session, sessionmaker

from lifeos.core.clock import ensure_utc, local_now, local_today
from lifeos.db.personal import FocusSession, Task
from lifeos.services.focus_service import FocusService
from lifeos.services.goal_service import GoalService
from lifeos.services.habit_service import HabitService
from lifeos.services.metrics import Metric, task_completion_rate
from lifeos.services.parsing import as_local_date, iso_week_bounds
from lifeos.services.task_service import TaskService
from lifeos.services.timeline_service import TimelineService
from lifeos.services.views import DashboardSnapshot


class DashboardService:
    def __init__(
        self,
        factory: sessionmaker[Session],
        goals: GoalService,
        tasks: TaskService,
        habits: HabitService,
        focus: FocusService,
        timeline: TimelineService,
    ) -> None:
        self._factory = factory
        self.goals = goals
        self.tasks = tasks
        self.habits = habits
        self.focus = focus
        self.timeline = timeline

    def snapshot(self, user_id: int, timezone: str) -> DashboardSnapshot:
        today = local_today(timezone)
        week_start, week_end = iso_week_bounds(today)
        open_tasks = self.tasks.list_tasks(user_id, timezone=timezone, status="open", sort="due")
        overdue = [task for task in open_tasks if task.overdue]
        habits = self.habits.list_habits(user_id, timezone=timezone)
        habits_due = [habit for habit in habits if not habit.checked_today]
        goals = self.goals.list_goals(user_id, timezone=timezone, status="active")
        running = self.focus.running(user_id, timezone=timezone)
        completion = self._task_completion(user_id, timezone, today, week_start, week_end)
        habit_metric = self._habit_roll_up(habits)
        focus_metric = self._focus_today(user_id, timezone, today)
        return DashboardSnapshot(
            timezone=timezone,
            today=today,
            open_tasks=open_tasks[:8],
            overdue_tasks=overdue,
            habits_due=habits_due,
            active_goals=goals,
            running_focus=running,
            task_completion=completion,
            habit_consistency=habit_metric,
            focus_today=focus_metric,
            recent_timeline=self.timeline.list_entries(user_id, limit=8),
        )

    def _task_completion(self, user_id: int, timezone: str, today, week_start, week_end) -> Metric:
        with self._factory() as session:
            tasks = session.query(Task).filter_by(user_id=user_id).all()
            completed = 0
            open_relevant = 0
            for task in tasks:
                completed_on = as_local_date(task.completed_at, timezone)
                if task.status == "completed" and completed_on and week_start <= completed_on <= week_end:
                    completed += 1
                elif task.status == "open":
                    due = task.due_date
                    if due is not None and due <= week_end:
                        open_relevant += 1
                    elif due is None:
                        created = as_local_date(task.created_at, timezone)
                        if created and week_start <= created <= week_end:
                            open_relevant += 1
        return task_completion_rate(completed, open_relevant)

    def _habit_roll_up(self, habits) -> Metric:
        if not habits:
            return Metric(
                key="habit_consistency",
                label="Habit consistency",
                value=None,
                display="n/a",
                formula="Average of each active habit's consistency window.",
                observation="No active habits yet.",
            )
        ratios = [habit.consistency.value for habit in habits if habit.consistency.value is not None]
        if not ratios:
            return Metric(
                key="habit_consistency",
                label="Habit consistency",
                value=None,
                display="n/a",
                formula="Average of each active habit's consistency window.",
                observation="Habits exist but have no measurable window.",
            )
        value = sum(ratios) / len(ratios)
        return Metric(
            key="habit_consistency",
            label="Habit consistency (average)",
            value=value,
            display=f"{value:.0%}",
            formula="Mean of each active habit's consistency (7-day for daily, 4-week for weekly).",
            observation=f"CALCULATION: mean of {len(ratios)} habit consistencies = {value:.0%}.",
        )

    def _focus_today(self, user_id: int, timezone: str, today) -> Metric:
        formula = (
            "Sum of elapsed minutes for sessions that started on this local date "
            "(running sessions use now − start)."
        )
        with self._factory() as session:
            rows = session.query(FocusSession).filter_by(user_id=user_id).all()
            if not rows:
                return Metric(
                    key="focus_today",
                    label="Focus minutes today",
                    value=None,
                    display="n/a",
                    formula=formula,
                    observation="No focus sessions recorded yet.",
                )
            total = 0.0
            now = local_now(timezone)
            for row in rows:
                started = as_local_date(row.started_at, timezone)
                if started != today:
                    continue
                end = row.ended_at or now
                total += max(0.0, (ensure_utc(end) - ensure_utc(row.started_at)).total_seconds() / 60.0)
        return Metric(
            key="focus_today",
            label="Focus minutes today",
            value=round(total, 1),
            display=f"{total:.0f} min",
            formula=formula,
            observation=f"FACT: {total:.0f} minute(s) of focus started today.",
        )
