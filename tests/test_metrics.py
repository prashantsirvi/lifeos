from __future__ import annotations

from datetime import date, timedelta

from lifeos.services.metrics import daily_streak, goal_progress, task_completion_rate, weekly_streak


def test_goal_progress_prefers_milestones() -> None:
    metric = goal_progress(1, 2, 10, 10)
    assert metric.value == 0.5
    assert metric.display == "1/2 (50%)"


def test_goal_progress_falls_back_to_tasks() -> None:
    metric = goal_progress(0, 0, 1, 4)
    assert metric.value == 0.25


def test_goal_progress_undefined_without_work() -> None:
    metric = goal_progress(0, 0, 0, 0)
    assert metric.value is None
    assert "undefined" in metric.observation.lower() or metric.display == "n/a"


def test_daily_streak_allows_today_unlogged() -> None:
    today = date(2026, 8, 18)
    days = {today - timedelta(days=1), today - timedelta(days=2)}
    assert daily_streak(days, today) == 2


def test_daily_streak_breaks_on_gap() -> None:
    today = date(2026, 8, 18)
    days = {today, today - timedelta(days=2)}
    assert daily_streak(days, today) == 1


def test_weekly_streak_counts_iso_weeks() -> None:
    today = date(2026, 8, 18)  # Tuesday, ISO week 34
    days = {date(2026, 8, 17), date(2026, 8, 10)}
    assert weekly_streak(days, today) == 2


def test_task_completion_undefined_when_empty() -> None:
    metric = task_completion_rate(0, 0)
    assert metric.value is None
