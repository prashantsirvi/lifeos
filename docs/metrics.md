# Metrics

Phase 1 metrics are deterministic. If there is not enough data, the value is **undefined** (`n/a`), not a fake 0%.

Each metric has a formula you can quote in a viva.

## Goal progress

1. If the goal has milestones: `completed_milestones / total_milestones`
2. Else if it has linked tasks (not cancelled): `completed_tasks / linked_tasks`
3. Else: undefined — “No linked milestones or tasks”

Milestones win because they are the goal’s own plan. Tasks are a fallback.

## Task completion (this ISO week, local timezone)

```
completed_this_iso_week
/ (completed_this_iso_week + open_tasks_due_this_week_or_overdue)
```

Open tasks with no due date count only if they were **created** this week.

Undefined when both sides are 0.

## Daily habit streak

Consecutive calendar days with a log, ending **today**, or **yesterday** if today is not logged yet.

A gap resets the streak to the latest consecutive run. Checking the same day twice does not add a day.

## Weekly habit streak

Consecutive ISO weeks with at least one log, ending this week, or last week if this week has no log yet.

## Habit consistency

- Daily: `logs in last 7 local days / 7`
- Weekly: `ISO weeks with ≥1 log in last 4 weeks / 4`

Dashboard “habit consistency” is the **mean** of each active habit’s consistency. No invented “habit score”.

## Focus duration

```
elapsed_minutes = (ended_at − started_at)
```

While running, `ended_at` is now. `planned_minutes` is a target (default 25). It is not the recorded duration.

Focus minutes today: sum of elapsed minutes for sessions that **started** on the local date. If no focus sessions exist at all, the metric is undefined. If sessions exist but none today, the value is 0 minutes (a real observation).
