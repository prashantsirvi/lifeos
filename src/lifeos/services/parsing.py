from __future__ import annotations

from datetime import UTC, date, datetime


class ParseError(ValueError):
    pass


PRIORITIES = ("low", "medium", "high")
TASK_STATUSES = ("open", "completed")
GOAL_STATUSES = ("active", "paused", "completed")
GOAL_CATEGORIES = ("academic", "career", "personal", "financial", "learning")
HORIZONS = ("short-term", "long-term")
CADENCES = ("daily", "weekly")
RECURRENCES = ("none", "daily", "weekly")


def parse_date(raw: str | None) -> date | None:
    text = (raw or "").strip()
    if not text:
        return None
    try:
        return date.fromisoformat(text)
    except ValueError as exc:
        raise ParseError(f"Date must be YYYY-MM-DD, got {text!r}") from exc


def parse_priority(raw: str | None) -> str:
    value = (raw or "medium").strip().lower()
    if value not in PRIORITIES:
        raise ParseError(f"Priority must be one of {', '.join(PRIORITIES)}")
    return value


def parse_recurrence(raw: str | None) -> str:
    value = (raw or "none").strip().lower()
    if value not in RECURRENCES:
        raise ParseError(f"Recurrence must be one of {', '.join(RECURRENCES)}")
    return value


def parse_cadence(raw: str | None) -> str:
    value = (raw or "daily").strip().lower()
    if value not in CADENCES:
        raise ParseError("Cadence must be daily or weekly")
    return value


def parse_positive_int(raw: str | None, default: int, *, name: str) -> int:
    text = (raw or "").strip()
    if not text:
        return default
    try:
        value = int(text)
    except ValueError as exc:
        raise ParseError(f"{name} must be an integer") from exc
    if value <= 0:
        raise ParseError(f"{name} must be positive")
    return value


def optional_int(raw: str | None) -> int | None:
    text = (raw or "").strip()
    if not text:
        return None
    try:
        return int(text)
    except ValueError as exc:
        raise ParseError("Expected an integer id") from exc


def iso_week_bounds(day: date) -> tuple[date, date]:
    start = date.fromisocalendar(day.isocalendar().year, day.isocalendar().week, 1)
    end = date.fromisocalendar(day.isocalendar().year, day.isocalendar().week, 7)
    return start, end


def as_local_date(moment: datetime | None, tz_name: str) -> date | None:
    if moment is None:
        return None
    from lifeos.core.clock import zone

    if moment.tzinfo is None:
        moment = moment.replace(tzinfo=UTC)
    return moment.astimezone(zone(tz_name)).date()
