from __future__ import annotations

from lifeos.core.context import LifeOSContext
from lifeos.db.models import Event


def test_emit_persists_and_notifies(context: LifeOSContext) -> None:
    seen: list[str] = []
    context.bus.subscribe(lambda event: seen.append(event.event_type))
    context.events.emit("TASK_CREATED", "test", payload={"id": 1}, user_id=context.owner_id)
    types = [event.event_type for event in context.events.recent(limit=10)]
    assert "APP_STARTED" in types
    assert "TASK_CREATED" in types
    assert "TASK_CREATED" in seen
    newest = context.events.recent(limit=1)[0]
    assert newest.event_type == "TASK_CREATED"
    assert newest.payload == {"id": 1}


def test_subscriber_exception_does_not_break_emit(context: LifeOSContext) -> None:
    def boom(_event: Event) -> None:
        raise RuntimeError("subscriber failed")

    context.bus.subscribe(boom)
    event = context.events.emit("SAFE_EVENT", "test")
    assert event.event_type == "SAFE_EVENT"


def test_unsubscribe(context: LifeOSContext) -> None:
    seen: list[str] = []

    def listener(event: Event) -> None:
        seen.append(event.event_type)

    context.bus.subscribe(listener)
    context.bus.unsubscribe(listener)
    context.events.emit("IGNORED", "test")
    assert "IGNORED" not in seen
