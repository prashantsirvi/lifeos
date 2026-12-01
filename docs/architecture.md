# Architecture

LifeOS is a local operating environment with five parts.

```
User
  -> Desktop shell (PySide6)
       -> Web UI (HTML/CSS/JS at localhost)
            -> LifeOS Core (FastAPI)
                 -> SQLite
                 -> Event bus
                 -> Services (profile, permissions, events)
```

## Why this split

**Core (FastAPI)** owns data, permissions, and rules. Anything that later talks to LifeOS — desktop, Android, tests — uses the same core.

**Web UI** is the face. Jinja templates keep most of the interface in Python, which is the language this project is taught and presented in.

**Desktop shell** is the window. It starts the core, shows real boot status, and embeds the UI in `QWebEngineView`. You do not open a browser for normal use.

**SQLite** is memory on disk. One file in `data/`. No server process.

**Event bus** is the spine. A service emits an event; the bus stores it and notifies subscribers (the live event stream today; analytics later).

## Request flow

This flow stays true as features are added:

1. Input (UI, later voice or a command)
2. Validate
3. Permission check
4. Confirm if the action is risky
5. Execute
6. Write an event
7. Update the UI

Phase 0 only uses this for profile edits and permission toggles. Device actions will reuse it.

## Process model (Phase 0)

One Python process:

- Uvicorn (the HTTP server) runs on a background thread
- Qt owns the main thread (Windows UI rules)

When an Android agent exists, the core can become its own process so a phone on the LAN can connect. That is opt-in and not the default. Default bind address remains `127.0.0.1`.

## What is a "slot"

Later engines (insights, automation, PC agent) are **slots**: the event log and permission catalog already have a place for them. They are not empty Python files. We add a package when the phase that needs it starts.

## Concepts

### FastAPI

A Python web framework. We use it as a **local** HTTP API, not as a public website. It also serves HTML pages to the desktop window.

### SQLAlchemy (ORM)

An Object-Relational Mapper. You work with Python objects (`User`, `Event`); SQLAlchemy turns that into SQL. We use the 2.0 style (`Mapped`, `mapped_column`) because it is explicit and works well with type hints.

### Alembic

Migration tool for SQLAlchemy. Schema changes become versioned scripts instead of "delete the database and start over". Phase 0 has one migration: the initial seven tables.

### Event bus

An in-process publish/subscribe object. `EventService.emit(...)` writes a row, then `EventBus.publish(...)` notifies listeners. The WebSocket endpoint is one listener.

## Security posture

- Bind `127.0.0.1` only by default
- Observation and automation permissions default **off**
- No secrets in source
- `events` is the audit log
- No silent monitoring in this phase (the PC agent does not exist yet)
