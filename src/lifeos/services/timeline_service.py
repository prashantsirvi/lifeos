from __future__ import annotations

from collections import defaultdict
from datetime import date

from sqlalchemy.orm import Session, sessionmaker

from lifeos.core.clock import local_today
from lifeos.db.personal import Goal, TimelineEntry
from lifeos.services.event_service import EventService
from lifeos.services.parsing import ParseError
from lifeos.services.views import TimelineView


class TimelineService:
    def __init__(self, factory: sessionmaker[Session], events: EventService) -> None:
        self._factory = factory
        self._events = events

    def list_entries(self, user_id: int, *, limit: int = 200) -> list[TimelineView]:
        with self._factory() as session:
            rows = (
                session.query(TimelineEntry)
                .filter_by(user_id=user_id)
                .order_by(TimelineEntry.occurred_on.desc(), TimelineEntry.id.desc())
                .limit(limit)
                .all()
            )
            return [self._to_view(session, row) for row in rows]

    def grouped_by_year(self, user_id: int) -> dict[int, list[TimelineView]]:
        grouped: dict[int, list[TimelineView]] = defaultdict(list)
        for entry in self.list_entries(user_id):
            grouped[entry.occurred_on.year].append(entry)
        return dict(sorted(grouped.items(), reverse=True))

    def add(
        self,
        user_id: int,
        *,
        title: str,
        body: str = "",
        occurred_on: date | None = None,
        kind: str = "event",
        goal_id: int | None = None,
        source: str = "user",
        timezone: str,
        event_source: str = "ui",
    ) -> TimelineView:
        text = title.strip()
        if not text:
            raise ParseError("Timeline title is required")
        when = occurred_on or local_today(timezone)
        with self._factory() as session:
            if goal_id is not None:
                if session.query(Goal).filter_by(id=goal_id, user_id=user_id).one_or_none() is None:
                    raise ParseError(f"Goal {goal_id} not found")
            row = TimelineEntry(
                user_id=user_id,
                goal_id=goal_id,
                occurred_on=when,
                title=text,
                body=body.strip(),
                kind=kind.strip() or "event",
                source=source,
            )
            session.add(row)
            session.commit()
            entry_id = row.id
        self._events.emit(
            "TIMELINE_ENTRY_CREATED",
            event_source,
            payload={"id": entry_id, "title": text},
            user_id=user_id,
        )
        with self._factory() as session:
            row = session.get(TimelineEntry, entry_id)
            assert row is not None
            return self._to_view(session, row)

    def add_system(self, user_id: int, title: str, *, timezone: str, kind: str, goal_id: int | None = None) -> None:
        self.add(
            user_id,
            title=title,
            occurred_on=local_today(timezone),
            kind=kind,
            goal_id=goal_id,
            source="system",
            timezone=timezone,
            event_source="core",
        )

    def _to_view(self, session: Session, row: TimelineEntry) -> TimelineView:
        goal_name = None
        if row.goal_id:
            goal = session.get(Goal, row.goal_id)
            goal_name = goal.name if goal else None
        return TimelineView(
            id=row.id,
            occurred_on=row.occurred_on,
            title=row.title,
            body=row.body,
            kind=row.kind,
            source=row.source,
            goal_id=row.goal_id,
            goal_name=goal_name,
        )
