from __future__ import annotations

from sqlalchemy.orm import Session, sessionmaker

from lifeos.core.clock import ensure_utc
from lifeos.db.base import utcnow
from lifeos.db.personal import FocusSession, Goal, Task
from lifeos.services.event_service import EventService
from lifeos.services.parsing import ParseError
from lifeos.services.views import FocusView


class FocusService:
    def __init__(self, factory: sessionmaker[Session], events: EventService) -> None:
        self._factory = factory
        self._events = events

    def running(self, user_id: int, *, timezone: str) -> FocusView | None:
        with self._factory() as session:
            row = (
                session.query(FocusSession)
                .filter_by(user_id=user_id, status="running")
                .order_by(FocusSession.id.desc())
                .one_or_none()
            )
            if row is None:
                return None
            return self._to_view(session, row, timezone)

    def recent(self, user_id: int, *, timezone: str, limit: int = 20) -> list[FocusView]:
        with self._factory() as session:
            rows = (
                session.query(FocusSession)
                .filter_by(user_id=user_id)
                .order_by(FocusSession.started_at.desc())
                .limit(limit)
                .all()
            )
            return [self._to_view(session, row, timezone) for row in rows]

    def start(
        self,
        user_id: int,
        *,
        planned_minutes: int = 25,
        task_id: int | None = None,
        goal_id: int | None = None,
        timezone: str,
        source: str = "ui",
    ) -> FocusView:
        if planned_minutes <= 0:
            raise ParseError("planned minutes must be positive")
        with self._factory() as session:
            existing = session.query(FocusSession).filter_by(user_id=user_id, status="running").one_or_none()
            if existing is not None:
                raise ParseError("A focus session is already running. Stop it first.")
            if task_id is not None:
                task = session.query(Task).filter_by(id=task_id, user_id=user_id).one_or_none()
                if task is None:
                    raise ParseError(f"Task {task_id} not found")
                if goal_id is None:
                    goal_id = task.goal_id
            if goal_id is not None:
                if session.query(Goal).filter_by(id=goal_id, user_id=user_id).one_or_none() is None:
                    raise ParseError(f"Goal {goal_id} not found")
            row = FocusSession(
                user_id=user_id,
                task_id=task_id,
                goal_id=goal_id,
                planned_minutes=planned_minutes,
                status="running",
            )
            session.add(row)
            session.commit()
            session_id = row.id
        self._events.emit(
            "FOCUS_STARTED",
            source,
            payload={"id": session_id, "planned_minutes": planned_minutes},
            user_id=user_id,
        )
        running = self.running(user_id, timezone=timezone)
        assert running is not None
        return running

    def stop(self, user_id: int, *, timezone: str, aborted: bool = False, source: str = "ui") -> FocusView:
        with self._factory() as session:
            row = session.query(FocusSession).filter_by(user_id=user_id, status="running").one_or_none()
            if row is None:
                raise ParseError("No running focus session")
            row.ended_at = utcnow()
            row.status = "aborted" if aborted else "completed"
            session.commit()
            session_id = row.id
        self._events.emit(
            "FOCUS_ENDED",
            source,
            payload={"id": session_id, "aborted": aborted},
            user_id=user_id,
        )
        with self._factory() as session:
            row = session.get(FocusSession, session_id)
            assert row is not None
            return self._to_view(session, row, timezone)

    def interrupt(self, user_id: int, *, timezone: str, source: str = "ui") -> FocusView:
        with self._factory() as session:
            row = session.query(FocusSession).filter_by(user_id=user_id, status="running").one_or_none()
            if row is None:
                raise ParseError("No running focus session")
            row.interruption_count += 1
            session_id = row.id
            count = row.interruption_count
            session.commit()
        self._events.emit(
            "FOCUS_INTERRUPTED",
            source,
            payload={"id": session_id, "count": count},
            user_id=user_id,
        )
        running = self.running(user_id, timezone=timezone)
        assert running is not None
        return running

    def _to_view(self, session: Session, row: FocusSession, timezone: str) -> FocusView:
        end = ensure_utc(row.ended_at or utcnow())
        elapsed = max(0.0, (end - ensure_utc(row.started_at)).total_seconds() / 60.0)
        task_title = None
        goal_name = None
        if row.task_id:
            task = session.get(Task, row.task_id)
            task_title = task.title if task else None
        if row.goal_id:
            goal = session.get(Goal, row.goal_id)
            goal_name = goal.name if goal else None
        return FocusView(
            id=row.id,
            status=row.status,
            planned_minutes=row.planned_minutes,
            interruption_count=row.interruption_count,
            started_at=row.started_at,
            ended_at=row.ended_at,
            elapsed_minutes=round(elapsed, 1),
            task_id=row.task_id,
            goal_id=row.goal_id,
            task_title=task_title,
            goal_name=goal_name,
        )
