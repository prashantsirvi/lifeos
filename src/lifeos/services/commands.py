from __future__ import annotations

import shlex
from dataclasses import dataclass

from lifeos.services.dashboard_service import DashboardService
from lifeos.services.event_service import EventService
from lifeos.services.parsing import ParseError, optional_int, parse_date, parse_positive_int

HELP_TEXT = """Commands (no AI — these are parsed locally):

  help
  goal add <name> [--why text] [--category career|academic|personal|financial|learning]
  goal list
  goal done <id>
  task add <title> [--goal ID] [--due YYYY-MM-DD] [--priority low|medium|high] [--tag name] [--repeat none|daily|weekly]
  task list
  task done <id>
  task postpone <id>
  habit add <name> [--daily|--weekly] [--goal ID]
  habit list
  habit check <id>
  focus start [--task ID] [--goal ID] [--minutes 25]
  focus stop
  focus abort
  timeline add <title> [--date YYYY-MM-DD] [--goal ID]
"""


@dataclass
class CommandResult:
    ok: bool
    message: str
    event_type: str | None = None


class CommandService:
    def __init__(self, dashboard: DashboardService, events: EventService) -> None:
        self._dash = dashboard
        self._events = events

    def execute(self, user_id: int, line: str, *, timezone: str, source: str = "console") -> CommandResult:
        text = line.strip()
        if not text:
            return CommandResult(False, "Type a command. Try: help")
        try:
            result = self._run(user_id, text, timezone=timezone, source=source)
        except ParseError as exc:
            result = CommandResult(False, str(exc))
        except Exception as exc:  # unexpected — still fail closed, no crash
            result = CommandResult(False, f"Command failed: {exc}")
        self._events.emit(
            "COMMAND_EXECUTED",
            source,
            payload={"line": text[:200], "ok": result.ok},
            result="ok" if result.ok else "error",
            user_id=user_id,
        )
        return result

    def _run(self, user_id: int, text: str, *, timezone: str, source: str) -> CommandResult:
        parts = shlex.split(text)
        verb = parts[0].lower()
        if verb == "help":
            return CommandResult(True, HELP_TEXT)
        if verb in {"goal", "task", "habit", "focus", "timeline"}:
            if len(parts) < 2:
                raise ParseError(f"Usage: {verb} <action> ...  (try help)")
            action = parts[1].lower()
            rest = parts[2:]
            args, flags = _split_flags(rest)
            handler = {
                ("goal", "add"): self._goal_add,
                ("goal", "list"): self._goal_list,
                ("goal", "done"): self._goal_done,
                ("task", "add"): self._task_add,
                ("task", "list"): self._task_list,
                ("task", "done"): self._task_done,
                ("task", "postpone"): self._task_postpone,
                ("habit", "add"): self._habit_add,
                ("habit", "list"): self._habit_list,
                ("habit", "check"): self._habit_check,
                ("focus", "start"): self._focus_start,
                ("focus", "stop"): self._focus_stop,
                ("focus", "abort"): self._focus_abort,
                ("timeline", "add"): self._timeline_add,
            }.get((verb, action))
            if handler is None:
                raise ParseError(f"Unknown command '{verb} {action}'. Try: help")
            return handler(user_id, args, flags, timezone, source)
        raise ParseError(f"Unknown command '{verb}'. Try: help")

    def _goal_add(self, user_id, args, flags, timezone, source) -> CommandResult:
        name = " ".join(args)
        goal = self._dash.goals.create(
            user_id,
            name=name,
            why_it_matters=flags.get("why", ""),
            category=flags.get("category", "personal"),
            timezone=timezone,
            source=source,
        )
        return CommandResult(True, f"Created goal #{goal.id}: {goal.name}", "GOAL_CREATED")

    def _goal_list(self, user_id, args, flags, timezone, source) -> CommandResult:
        goals = self._dash.goals.list_goals(user_id, timezone=timezone)
        if not goals:
            return CommandResult(True, "No goals yet.")
        lines = [f"#{g.id} [{g.status}] {g.name} — {g.progress.display}" for g in goals]
        return CommandResult(True, "\n".join(lines))

    def _goal_done(self, user_id, args, flags, timezone, source) -> CommandResult:
        goal_id = _require_id(args, "goal done <id>")
        goal = self._dash.goals.complete(user_id, goal_id, timezone=timezone, source=source)
        return CommandResult(True, f"Completed goal #{goal.id}: {goal.name}", "GOAL_COMPLETED")

    def _task_add(self, user_id, args, flags, timezone, source) -> CommandResult:
        title = " ".join(args)
        task = self._dash.tasks.create(
            user_id,
            title=title,
            goal_id=optional_int(flags.get("goal")),
            due_date=parse_date(flags.get("due")),
            priority=flags.get("priority", "medium"),
            category=flags.get("tag", ""),
            recurrence=flags.get("repeat", "none"),
            timezone=timezone,
            source=source,
        )
        return CommandResult(True, f"Created task #{task.id}: {task.title}", "TASK_CREATED")

    def _task_list(self, user_id, args, flags, timezone, source) -> CommandResult:
        tasks = self._dash.tasks.list_tasks(user_id, timezone=timezone, status="open")
        if not tasks:
            return CommandResult(True, "No open tasks.")
        lines = []
        for task in tasks:
            due = task.due_date.isoformat() if task.due_date else "no due date"
            mark = " OVERDUE" if task.overdue else ""
            lines.append(f"#{task.id} [{task.priority}] {task.title} — {due}{mark}")
        return CommandResult(True, "\n".join(lines))

    def _task_done(self, user_id, args, flags, timezone, source) -> CommandResult:
        task_id = _require_id(args, "task done <id>")
        task = self._dash.tasks.complete(user_id, task_id, timezone=timezone, source=source)
        return CommandResult(True, f"Completed task #{task.id}: {task.title}", "TASK_COMPLETED")

    def _task_postpone(self, user_id, args, flags, timezone, source) -> CommandResult:
        task_id = _require_id(args, "task postpone <id>")
        task = self._dash.tasks.postpone(user_id, task_id, timezone=timezone, source=source)
        return CommandResult(True, f"Postponed #{task.id} to {task.due_date} (count {task.postponed_count})")

    def _habit_add(self, user_id, args, flags, timezone, source) -> CommandResult:
        cadence = "weekly" if "weekly" in flags else "daily"
        habit = self._dash.habits.create(
            user_id,
            name=" ".join(args),
            cadence=cadence,
            goal_id=optional_int(flags.get("goal")),
            timezone=timezone,
            source=source,
        )
        return CommandResult(True, f"Created {habit.cadence} habit #{habit.id}: {habit.name}")

    def _habit_list(self, user_id, args, flags, timezone, source) -> CommandResult:
        habits = self._dash.habits.list_habits(user_id, timezone=timezone)
        if not habits:
            return CommandResult(True, "No active habits.")
        lines = [
            f"#{h.id} {h.name} [{h.cadence}] streak {h.streak.display}"
            + (" ✓ today" if h.checked_today else "")
            for h in habits
        ]
        return CommandResult(True, "\n".join(lines))

    def _habit_check(self, user_id, args, flags, timezone, source) -> CommandResult:
        habit_id = _require_id(args, "habit check <id>")
        habit = self._dash.habits.check(user_id, habit_id, timezone=timezone, source=source)
        return CommandResult(True, f"Checked habit #{habit.id}: {habit.name} (streak {habit.streak.display})")

    def _focus_start(self, user_id, args, flags, timezone, source) -> CommandResult:
        session = self._dash.focus.start(
            user_id,
            planned_minutes=parse_positive_int(flags.get("minutes"), 25, name="minutes"),
            task_id=optional_int(flags.get("task")),
            goal_id=optional_int(flags.get("goal")),
            timezone=timezone,
            source=source,
        )
        return CommandResult(True, f"Focus session #{session.id} started ({session.planned_minutes} min planned).")

    def _focus_stop(self, user_id, args, flags, timezone, source) -> CommandResult:
        session = self._dash.focus.stop(user_id, timezone=timezone, source=source)
        return CommandResult(True, f"Focus ended. Elapsed {session.elapsed_minutes:.0f} min.")

    def _focus_abort(self, user_id, args, flags, timezone, source) -> CommandResult:
        session = self._dash.focus.stop(user_id, timezone=timezone, aborted=True, source=source)
        return CommandResult(True, f"Focus aborted after {session.elapsed_minutes:.0f} min.")

    def _timeline_add(self, user_id, args, flags, timezone, source) -> CommandResult:
        entry = self._dash.timeline.add(
            user_id,
            title=" ".join(args),
            occurred_on=parse_date(flags.get("date")),
            goal_id=optional_int(flags.get("goal")),
            timezone=timezone,
            event_source=source,
        )
        return CommandResult(True, f"Timeline #{entry.id} on {entry.occurred_on}: {entry.title}")


def _require_id(args: list[str], usage: str) -> int:
    if not args:
        raise ParseError(f"Usage: {usage}")
    try:
        return int(args[0])
    except ValueError as exc:
        raise ParseError(f"Usage: {usage}") from exc


def _split_flags(tokens: list[str]) -> tuple[list[str], dict[str, str]]:
    args: list[str] = []
    flags: dict[str, str] = {}
    index = 0
    while index < len(tokens):
        token = tokens[index]
        if token.startswith("--"):
            key = token[2:]
            if index + 1 < len(tokens) and not tokens[index + 1].startswith("--"):
                flags[key] = tokens[index + 1]
                index += 2
            else:
                flags[key] = "1"
                index += 1
        else:
            args.append(token)
            index += 1
    return args, flags
