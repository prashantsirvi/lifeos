"""Deterministic personal-core formulas. No ML. None means insufficient data."""

from __future__ import annotations

from datetime import date, timedelta

from lifeos.services.views import Metric


def ratio_metric(
    *,
    key: str,
    label: str,
    numerator: int,
    denominator: int,
    formula: str,
    empty_observation: str,
) -> Metric:
    if denominator <= 0:
        return Metric(
            key=key,
            label=label,
            value=None,
            display="n/a",
            formula=formula,
            observation=empty_observation,
        )
    value = numerator / denominator
    return Metric(
        key=key,
        label=label,
        value=value,
        display=f"{numerator}/{denominator} ({value:.0%})",
        formula=formula,
        observation=f"CALCULATION: {numerator} ÷ {denominator} = {value:.0%}.",
    )


def goal_progress(milestone_done: int, milestone_total: int, task_done: int, task_total: int) -> Metric:
    """Milestones first; otherwise linked (non-cancelled) tasks. Undefined if neither exists."""
    formula = (
        "If milestones exist: completed_milestones / total_milestones. "
        "Else if linked tasks exist: completed_tasks / non-cancelled_tasks. "
        "Else: undefined."
    )
    if milestone_total > 0:
        return ratio_metric(
            key="goal_progress",
            label="Goal progress",
            numerator=milestone_done,
            denominator=milestone_total,
            formula=formula,
            empty_observation="No milestones yet.",
        )
    if task_total > 0:
        return ratio_metric(
            key="goal_progress",
            label="Goal progress",
            numerator=task_done,
            denominator=task_total,
            formula=formula,
            empty_observation="No linked tasks yet.",
        )
    return Metric(
        key="goal_progress",
        label="Goal progress",
        value=None,
        display="n/a",
        formula=formula,
        observation="No linked milestones or tasks, so progress is undefined — not 0%.",
    )


def daily_streak(logged_days: set[date], today: date) -> int:
    """Consecutive calendar days ending today, or yesterday if today is not logged yet."""
    if not logged_days:
        return 0
    cursor = today if today in logged_days else today - timedelta(days=1)
    if cursor not in logged_days:
        return 0
    streak = 0
    while cursor in logged_days:
        streak += 1
        cursor -= timedelta(days=1)
    return streak


def weekly_streak(logged_days: set[date], today: date) -> int:
    """Consecutive ISO weeks with at least one log, ending this week or last week."""
    weeks = {day.isocalendar()[:2] for day in logged_days}
    if not weeks:
        return 0
    cursor = today
    current_week = cursor.isocalendar()[:2]
    if current_week not in weeks:
        cursor = today - timedelta(days=7)
        if cursor.isocalendar()[:2] not in weeks:
            return 0
    streak = 0
    while cursor.isocalendar()[:2] in weeks:
        streak += 1
        cursor -= timedelta(days=7)
    return streak


def daily_consistency(logged_days: set[date], today: date, window: int = 7) -> Metric:
    """logged days in [today-(window-1), today] / window."""
    formula = f"count(logs in last {window} local days) / {window}"
    hits = sum(1 for offset in range(window) if (today - timedelta(days=offset)) in logged_days)
    return ratio_metric(
        key="habit_consistency",
        label=f"{window}-day consistency",
        numerator=hits,
        denominator=window,
        formula=formula,
        empty_observation="No window to measure.",
    )


def weekly_consistency(logged_days: set[date], today: date, window: int = 4) -> Metric:
    """ISO weeks with ≥1 log in the last `window` weeks, including this week, / window."""
    formula = f"count(ISO weeks with ≥1 log in last {window} weeks) / {window}"
    hits = 0
    cursor = today
    for _ in range(window):
        week = cursor.isocalendar()[:2]
        if any(day.isocalendar()[:2] == week for day in logged_days):
            hits += 1
        cursor -= timedelta(days=7)
    return ratio_metric(
        key="habit_consistency",
        label=f"{window}-week consistency",
        numerator=hits,
        denominator=window,
        formula=formula,
        empty_observation="No window to measure.",
    )


def task_completion_rate(completed_in_week: int, still_open_relevant: int) -> Metric:
    """C / (C + O) for the local ISO week. O = open tasks due this week or overdue."""
    formula = (
        "completed_this_iso_week / (completed_this_iso_week + open_tasks_due_this_week_or_overdue). "
        "Undefined when both are 0."
    )
    return ratio_metric(
        key="task_completion",
        label="This week's task completion",
        numerator=completed_in_week,
        denominator=completed_in_week + still_open_relevant,
        formula=formula,
        empty_observation="No tasks due, overdue, or completed this week — not enough data.",
    )
