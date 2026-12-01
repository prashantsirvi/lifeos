# Permissions

LifeOS is permission-first. Observation and automation are **denied** until you turn them on.

A permission is not a UI checkbox that does nothing. In Phase 0 the PC agent is not built, so enabling `pc.monitor.apps` does not start monitoring. It *does* persist the grant and emit `PERMISSION_CHANGED`. Phase 2 will read the same flags before observing anything.

## Kinds of permission

| Kind | Examples | Default |
| --- | --- | --- |
| Observation | app usage, idle time, file activity | deny |
| Device control | open apps, power actions | deny |
| Communication | Android pairing | deny |
| Assistant | proactive notifications | deny |
| Data | export | deny |

Profile editing is local first-party use of the app. It is not a gated observation permission.

## Risk levels (for later actions)

When the Action engine exists, actions will carry a risk level:

- `LOW` — open an application
- `MEDIUM` — move files
- `HIGH` — delete files, shutdown

High-risk actions will require confirmation: Allow once / Always allow / Deny.

Phase 0 does not execute device actions. The catalog still records a `risk` on each permission so the UI can show how serious a grant is.

## Seeded codes

| Code | Category | Risk | Meaning |
| --- | --- | --- | --- |
| `pc.monitor.apps` | Observation | LOW | Active application usage |
| `pc.monitor.idle` | Observation | LOW | Idle / away time |
| `pc.monitor.files` | Observation | MEDIUM | File create/move/delete signals |
| `pc.control.apps` | Device control | LOW | Open supported applications |
| `pc.control.power` | Device control | HIGH | Shutdown / restart (explicit only) |
| `android.pair` | Communication | MEDIUM | Pair a phone agent |
| `assistant.proactive` | Assistant | LOW | Unsolicited notifications |
| `data.export` | Data | MEDIUM | Export personal data |

## Audit

Every grant or revoke writes `PERMISSION_CHANGED` with `{ "code", "granted" }` in the payload. The event stream is the audit trail you can see.
