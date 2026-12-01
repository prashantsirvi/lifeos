# Development roadmap

Build in vertical slices. Each phase ends with a runnable app and tests. Do not create empty packages for future engines.

## Phase 0 — Foundation

Desktop environment: config, SQLite, events, permissions, profile, dashboard shell, boot splash with real subsystem status.

## Phase 1 — Personal Core (current)

Goals, tasks, habits, focus sessions, timeline. Dashboard answers “what do I need to do?” with real data. Text command console for CRUD. Documented formulas for streaks and completion rate. See [metrics.md](metrics.md).

## Phase 2 — Permitted observation

Permission UI already exists; this phase makes it gate a Windows PC agent (active app + idle time). Activity store. Context: time, current app, focus state.

## Phase 3 — Understanding

Deterministic analytics. Rule-based insights labeled FACT / CALCULATION / CORRELATION / INFERENCE / RECOMMENDATION. Weekly review. Growth metrics with formulas. No machine learning.

## Phase 4 — Action

Generic Action engine, risk, confirmation. Open an application on the PC. Named routines stored as data. Every action is an event.

## Phase 5 — Second brain

Notes and reflections linked to goals and timeline. SQLite FTS5 search first. Knowledge graph second. Semantic search only if needed.

## Phase 6 — Assistant

Intent parser over real LifeOS data. Optional LLM for language only, never for permissions or statistics. Voice as an input adapter. Personality cannot change facts.

## Phase 7 — Device network

Pairing, LAN transport, Kotlin Android agent. Honest OS limits. Device Command Center becomes real. Same Action engine as the PC.

## Phase 8 — Adaptive experience

Boot polish, routine discovery with approval, backup/export/encryption hardening. Predictions only when the data supports them.

## College viva checkpoint

After Phase 1 the system is a complete story: Python, OOP, database, API, desktop UI, permissions, events. After Phase 3 it also has analytics you can defend with formulas.
