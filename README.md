# LifeOS

**Your life. Your data. Your devices. One intelligence layer.**

LifeOS is a local-first personal digital operating system. It is not a to-do app, a Notion clone, or a generic chatbot. It is being built to model how *you* work — using only information you have given it permission to use.

This repository is at **Phase 1 (Personal Core)**. The desktop app stores goals, tasks, habits, focus sessions, and a timeline. Insights and device observation are still later phases.

## What exists today

- A native Windows desktop window (PySide6) that embeds the LifeOS UI
- A local Python core (FastAPI) bound to `127.0.0.1` only
- SQLite storage for profile, permissions, devices, events, and personal core
- Goals, tasks, habits, focus, timeline, with documented metric formulas
- A text command console (`shlex`, no LLM)
- An event bus that writes an audit log and streams events live to the UI
- A permission catalog that defaults **off** for observation and automation

What does **not** exist yet: PC monitoring, Android, insight engine, or an AI assistant. See [docs/development-roadmap.md](docs/development-roadmap.md). Metric formulas: [docs/metrics.md](docs/metrics.md).

## Requirements

- Windows 10/11 (desktop shell is Windows-first)
- Python 3.11 or newer (3.13 is fine)

## Setup

From the project folder:

```powershell
python -m venv .venv
.\.venv\Scripts\activate
pip install -e ".[dev]"
```

Copy `.env.example` to `.env` if you want to change the port or data directory. The defaults are safe.

## Run

```powershell
python -m lifeos
```

This starts the local core, shows a boot splash with **real** subsystem status, then opens the dashboard.

Core only (no desktop window — useful if you want to open the UI in a browser while debugging):

```powershell
python -m lifeos --core-only
```

Then visit `http://127.0.0.1:8765`. Prefer the desktop app for normal use.

## Tests

```powershell
pytest
```

## Project layout (why `src/`)

Python code lives in `src/lifeos/` instead of a `lifeos/` folder at the repo root.

**What this is:** a `src` layout. The package you import (`lifeos`) is not the same folder you run tests from.

**Why we need it:** if `lifeos/` sat at the repo root, `import lifeos` could pick up the raw folder instead of the installed package. That hides packaging bugs and breaks later when we add `pip install -e .`.

**Where it fits:** every `from lifeos...` import goes through this package. The desktop shell, API, database, and services are all inside it.

```
src/lifeos/          the application package
  core/              composition root + event bus
  db/                SQLAlchemy models, sessions, seed
  services/          profile, permissions, events, personal core, commands
  api/               FastAPI (the local HTTP core)
  ui/                HTML/CSS/JS served by the core
  desktop/           PySide6 window that embeds the UI
docs/                architecture you can explain in a viva
tests/               pytest
data/                local SQLite file (not committed)
```

## Concepts you should be able to explain

1. **Core vs shell.** FastAPI is the brain. PySide6 is only a window that loads `http://127.0.0.1:<port>`.
2. **Event bus.** When something happens, LifeOS records it and notifies listeners. The UI does not special-case every feature.
3. **ORM.** SQLAlchemy maps Python classes to SQLite tables so we do not write raw SQL for every read/write.
4. **Permissions default deny.** Observation and device control stay off until you enable them.
5. **Local-first.** Nothing leaves this machine. There is no cloud API.
6. **Deterministic metrics.** Streaks and completion rates are formulas, not vibes. See [docs/metrics.md](docs/metrics.md).

## Security defaults

- The core listens on `127.0.0.1` (this computer only)
- Monitoring permissions start as **denied**
- Secrets belong in `.env`, never in source
- The `events` table is the audit trail

## Documentation

- [Architecture](docs/architecture.md)
- [Database](docs/database.md)
- [Metrics](docs/metrics.md)
- [Permissions](docs/permissions.md)
- [Development roadmap](docs/development-roadmap.md)
