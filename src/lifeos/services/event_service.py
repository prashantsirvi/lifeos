from __future__ import annotations

from collections.abc import Sequence

from sqlalchemy.orm import Session, sessionmaker

from lifeos.core.bus import EventBus
from lifeos.db.models import Event


class EventService:
    def __init__(self, factory: sessionmaker[Session], bus: EventBus) -> None:
        self._factory = factory
        self._bus = bus

    def emit(
        self,
        event_type: str,
        source: str,
        *,
        payload: dict | None = None,
        result: str = "ok",
        user_id: int | None = None,
        device_id: int | None = None,
    ) -> Event:
        event = Event(
            event_type=event_type,
            source=source,
            payload=payload or {},
            result=result,
            user_id=user_id,
            device_id=device_id,
        )
        with self._factory() as session:
            session.add(event)
            session.commit()
            session.refresh(event)
            # Detach a snapshot so callers can use it after the session closes.
            snapshot = Event(
                id=event.id,
                occurred_at=event.occurred_at,
                event_type=event.event_type,
                source=event.source,
                payload=dict(event.payload or {}),
                result=event.result,
                user_id=event.user_id,
                device_id=event.device_id,
            )
        self._bus.publish(snapshot)
        return snapshot

    def recent(self, limit: int = 40) -> Sequence[Event]:
        with self._factory() as session:
            rows = (
                session.query(Event)
                .order_by(Event.occurred_at.desc(), Event.id.desc())
                .limit(limit)
                .all()
            )
            return [
                Event(
                    id=row.id,
                    occurred_at=row.occurred_at,
                    event_type=row.event_type,
                    source=row.source,
                    payload=dict(row.payload or {}),
                    result=row.result,
                    user_id=row.user_id,
                    device_id=row.device_id,
                )
                for row in rows
            ]
