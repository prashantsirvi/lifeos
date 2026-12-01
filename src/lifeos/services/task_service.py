from __future__ import annotations

from datetime import timedelta

from sqlalchemy import or_
from sqlalchemy.orm import Session, sessionmaker

from lifeos.core.clock import local_today
from lifeos.db.base import utcnow
from lifeos.db.personal import Goal, Task
from lifeos.services.event_service import EventService
from lifeos.services.parsing import ParseError, parse_priority, parse_recurrence
from lifeos.services.views import TaskView

PRIORITY_ORDER = {"high": 0, "medium": 1, "low": 2}


class TaskService:
    def __init__(self, factory: sessionmaker[Session], events: EventService) -> None:
        self._factory = factory
        self._events = events

    def list_tasks(
        self,
        user_id: int,
        *,
        timezone: str,
        status: str | None = "open",
        goal_id: int | None = None,
        category: str | None = None,
        query: str | None = None,
        sort: str = "due",
    ) -> list[TaskView]:
        today = local_today(timezone)
        with self._factory() as session:
            q = session.query(Task).filter_by(user_id=user_id)
            if status and status != "all":
                q = q.filter_by(status=status)
            if goal_id is not None:
                q = q.filter_by(goal_id=goal_id)
            if category:
                q = q.filter_by(category=category.strip())
            if query:
                needle = f"%{query.strip()}%"
                q = q.filter(or_(Task.title.ilike(needle), Task.notes.ilike(needle), Task.category.ilike(needle)))
            rows = q.all()
            views = [self._to_view(session, row, today) for row in rows]
        return _sort_tasks(views, sort)

    def get(self, user_id: int, task_id: int, *, timezone: str) -> TaskView:
        today = local_today(timezone)
        with self._factory() as session:
            task = self._owned(session, user_id, task_id)
            return self._to_view(session, task, today)

    def create(
        self,
        user_id: int,
        *,
        title: str,
        notes: str = "",
        priority: str = "medium",
        category: str = "",
        due_date=None,
        goal_id: int | None = None,
        recurrence: str = "none",
        timezone: str,
        source: str = "ui",
    ) -> TaskView:
        name = title.strip()
        if not name:
            raise ParseError("Task title is required")
        priority = parse_priority(priority)
        recurrence = parse_recurrence(recurrence)
        with self._factory() as session:
            if goal_id is not None:
                self._require_goal(session, user_id, goal_id)
            task = Task(
                user_id=user_id,
                goal_id=goal_id,
                title=name,
                notes=notes.strip(),
                priority=priority,
                category=category.strip(),
                due_date=due_date,
                recurrence=recurrence,
                status="open",
            )
            session.add(task)
            session.commit()
            task_id = task.id
        self._events.emit("TASK_CREATED", source, payload={"id": task_id, "title": name}, user_id=user_id)
        return self.get(user_id, task_id, timezone=timezone)

    def update(
        self,
        user_id: int,
        task_id: int,
        *,
        title: str,
        notes: str,
        priority: str,
        category: str,
        due_date,
        goal_id: int | None,
        recurrence: str,
        timezone: str,
        source: str = "ui",
    ) -> TaskView:
        with self._factory() as session:
            task = self._owned(session, user_id, task_id)
            if goal_id is not None:
                self._require_goal(session, user_id, goal_id)
            task.title = title.strip() or task.title
            task.notes = notes.strip()
            task.priority = parse_priority(priority)
            task.category = category.strip()
            task.due_date = due_date
            task.goal_id = goal_id
            task.recurrence = parse_recurrence(recurrence)
            session.commit()
        self._events.emit("TASK_UPDATED", source, payload={"id": task_id}, user_id=user_id)
        return self.get(user_id, task_id, timezone=timezone)

    def complete(self, user_id: int, task_id: int, *, timezone: str, source: str = "ui") -> TaskView:
        spawned_id = None
        with self._factory() as session:
            task = self._owned(session, user_id, task_id)
            if task.status == "completed":
                return self._to_view(session, task, local_today(timezone))
            task.status = "completed"
            task.completed_at = utcnow()
            if task.recurrence in {"daily", "weekly"}:
                delta = timedelta(days=1 if task.recurrence == "daily" else 7)
                base = task.due_date or local_today(timezone)
                clone = Task(
                    user_id=user_id,
                    goal_id=task.goal_id,
                    title=task.title,
                    notes=task.notes,
                    priority=task.priority,
                    category=task.category,
                    due_date=base + delta,
                    recurrence=task.recurrence,
                    status="open",
                )
                session.add(clone)
                session.flush()
                spawned_id = clone.id
            session.commit()
            result_id = task.id
        self._events.emit("TASK_COMPLETED", source, payload={"id": result_id}, user_id=user_id)
        if spawned_id is not None:
            self._events.emit(
                "TASK_CREATED",
                source,
                payload={"id": spawned_id, "from_recurrence": result_id},
                user_id=user_id,
            )
        return self.get(user_id, result_id, timezone=timezone)

    def postpone(self, user_id: int, task_id: int, *, timezone: str, source: str = "ui") -> TaskView:
        today = local_today(timezone)
        with self._factory() as session:
            task = self._owned(session, user_id, task_id)
            if task.status != "open":
                raise ParseError("Only open tasks can be postponed")
            task.postponed_count += 1
            current = task.due_date or today
            task.due_date = max(current, today) + timedelta(days=1)
            count = task.postponed_count
            due = task.due_date
            session.commit()
        self._events.emit(
            "TASK_POSTPONED",
            source,
            payload={"id": task_id, "count": count, "due": str(due)},
            user_id=user_id,
        )
        return self.get(user_id, task_id, timezone=timezone)

    def delete(self, user_id: int, task_id: int, *, source: str = "ui") -> None:
        with self._factory() as session:
            task = self._owned(session, user_id, task_id)
            session.delete(task)
            session.commit()
        self._events.emit("TASK_DELETED", source, payload={"id": task_id}, user_id=user_id)

    def _owned(self, session: Session, user_id: int, task_id: int) -> Task:
        task = session.query(Task).filter_by(id=task_id, user_id=user_id).one_or_none()
        if task is None:
            raise ParseError(f"Task {task_id} not found")
        return task

    def _require_goal(self, session: Session, user_id: int, goal_id: int) -> None:
        exists = session.query(Goal).filter_by(id=goal_id, user_id=user_id).one_or_none()
        if exists is None:
            raise ParseError(f"Goal {goal_id} not found")

    def _to_view(self, session: Session, task: Task, today) -> TaskView:
        goal_name = None
        if task.goal_id:
            goal = session.get(Goal, task.goal_id)
            goal_name = goal.name if goal else None
        overdue = task.status == "open" and task.due_date is not None and task.due_date < today
        return TaskView(
            id=task.id,
            title=task.title,
            notes=task.notes,
            status=task.status,
            priority=task.priority,
            category=task.category,
            due_date=task.due_date,
            recurrence=task.recurrence,
            postponed_count=task.postponed_count,
            goal_id=task.goal_id,
            goal_name=goal_name,
            created_at=task.created_at,
            completed_at=task.completed_at,
            overdue=overdue,
        )


def _sort_tasks(views: list[TaskView], sort: str) -> list[TaskView]:
    if sort == "priority":
        return sorted(
            views,
            key=lambda item: (PRIORITY_ORDER.get(item.priority, 9), item.due_date or date_max(), item.id),
        )
    if sort == "created":
        return sorted(views, key=lambda item: item.created_at, reverse=True)
    return sorted(
        views,
        key=lambda item: (
            item.due_date is None,
            item.due_date or date_max(),
            PRIORITY_ORDER.get(item.priority, 9),
            item.id,
        ),
    )


def date_max():
    from datetime import date

    return date.max
