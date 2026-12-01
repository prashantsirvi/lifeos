# Database

Phase 0 uses SQLite via SQLAlchemy. The file is `data/lifeos.db` (gitignored).

We start with seven foundation tables. Phase 1 adds the personal-core tables below.

## Why SQLite

It is a library, not a server. The database is a file on this machine. That matches local-first: if the app is closed, the data is still here, and nothing is listening on the network.

PostgreSQL is a later option if several devices must share one server. It is not justified yet.

## Tables

### users

The local owner of this LifeOS install. Phase 0 is single-user. The table exists so we do not have to invent a user model later.

| Column | Purpose |
| --- | --- |
| id | Primary key |
| username | Stable local identifier (`owner`) |
| password_hash | Unused in Phase 0; reserved for an optional PIN |
| created_at | When this install was first seeded |

### profiles

One profile per user. Short identity fields that are always present.

| Column | Purpose |
| --- | --- |
| display_name | What the dashboard calls you |
| timezone | IANA name, e.g. `Asia/Kolkata` |
| education | Optional free text |
| summary | Optional short self-description |

### profile_attributes

Extensible Know Myself facts. Instead of fifty columns, each fact is a row: category + key + value.

Examples: category `skills`, key `python`, value `Python`.

### settings

Key/value application settings (not permissions). Example: `schema_note=phase-0`.

### permissions

Per-user grant flags. Unique on `(user_id, code)`. `granted` defaults to false for observation and control codes.

### devices

Known devices. Phase 0 seeds `this-pc`. A phone row appears when pairing exists (Phase 7).

### events

Append-only audit and activity log.

| Column | Purpose |
| --- | --- |
| occurred_at | UTC timestamp |
| event_type | e.g. `APP_STARTED` |
| source | e.g. `core`, `ui` |
| payload | JSON; keep it small; avoid secrets |
| result | `ok`, `denied`, `error` |
| user_id / device_id | Optional links |

## Phase 1 tables (personal core)

### goals / goal_milestones / goal_skills

A goal is more than a title: why it matters, category, horizon, deadline, skills, milestones. Progress is **calculated**, never stored as a vanity percentage. See [metrics.md](metrics.md).

### tasks

Open/completed work, optional `goal_id`, priority, due date, category, recurrence (`none|daily|weekly`), `postponed_count`. Completing a recurring task keeps the original completed and inserts the next occurrence.

### habits / habit_logs

Daily or weekly habits. One log row per habit per local date (`uq_habit_day`). Streaks and consistency are calculated from logs.

### focus_sessions

A session is `running`, `completed`, or `aborted`. Only one running session per user. Duration is elapsed time, not the planned Pomodoro length.

### timeline_entries

Dated personal history. Completing a goal writes a system entry. You can also add events by hand.

## Event types

Phase 0: `APP_STARTED`, `APP_STOPPED`, `PROFILE_UPDATED`, `PERMISSION_CHANGED`

Phase 1: `GOAL_CREATED`, `GOAL_UPDATED`, `GOAL_COMPLETED`, `TASK_CREATED`, `TASK_UPDATED`, `TASK_COMPLETED`, `TASK_POSTPONED`, `TASK_DELETED`, `HABIT_CREATED`, `HABIT_CHECKED`, `HABIT_ARCHIVED`, `FOCUS_STARTED`, `FOCUS_ENDED`, `FOCUS_INTERRUPTED`, `TIMELINE_ENTRY_CREATED`, `COMMAND_EXECUTED`

## Migrations

Alembic lives in `alembic/`. On startup the core runs `upgrade head`. Tests skip Alembic and use `create_all` on an in-memory database so they stay fast and isolated.
