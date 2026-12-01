from __future__ import annotations

from sqlalchemy.orm import Session, sessionmaker

from lifeos.core.clock import local_today
from lifeos.db.base import utcnow
from lifeos.db.personal import Goal, GoalMilestone, GoalSkill, Task, TimelineEntry
from lifeos.services.event_service import EventService
from lifeos.services.metrics import goal_progress
from lifeos.services.parsing import GOAL_CATEGORIES, HORIZONS, ParseError
from lifeos.services.views import GoalView, MilestoneView


class GoalService:
    def __init__(self, factory: sessionmaker[Session], events: EventService) -> None:
        self._factory = factory
        self._events = events

    def list_goals(self, user_id: int, *, timezone: str, status: str | None = None) -> list[GoalView]:
        with self._factory() as session:
            query = session.query(Goal).filter_by(user_id=user_id)
            if status:
                query = query.filter_by(status=status)
            rows = query.order_by(Goal.status.asc(), Goal.deadline.asc(), Goal.id.asc()).all()
            return [self._to_view(session, row, timezone) for row in rows]

    def get(self, user_id: int, goal_id: int, *, timezone: str) -> GoalView:
        with self._factory() as session:
            goal = self._owned(session, user_id, goal_id)
            return self._to_view(session, goal, timezone)

    def create(
        self,
        user_id: int,
        *,
        name: str,
        description: str = "",
        why_it_matters: str = "",
        category: str = "personal",
        horizon: str = "short-term",
        deadline=None,
        skills: list[str] | None = None,
        source: str = "ui",
        timezone: str = "Asia/Kolkata",
    ) -> GoalView:
        title = name.strip()
        if not title:
            raise ParseError("Goal name is required")
        category = (category or "personal").strip().lower()
        if category not in GOAL_CATEGORIES:
            raise ParseError(f"Category must be one of {', '.join(GOAL_CATEGORIES)}")
        horizon = (horizon or "short-term").strip().lower()
        if horizon not in HORIZONS:
            raise ParseError(f"Horizon must be one of {', '.join(HORIZONS)}")
        with self._factory() as session:
            goal = Goal(
                user_id=user_id,
                name=title,
                description=description.strip(),
                why_it_matters=why_it_matters.strip(),
                category=category,
                horizon=horizon,
                deadline=deadline,
                status="active",
            )
            session.add(goal)
            session.flush()
            for skill in _unique(skills or []):
                session.add(GoalSkill(goal_id=goal.id, name=skill))
            session.commit()
            goal_id = goal.id
        self._events.emit("GOAL_CREATED", source, payload={"id": goal_id, "name": title}, user_id=user_id)
        return self.get(user_id, goal_id, timezone=timezone)

    def update(
        self,
        user_id: int,
        goal_id: int,
        *,
        name: str,
        description: str,
        why_it_matters: str,
        category: str,
        horizon: str,
        deadline,
        skills: list[str] | None,
        timezone: str,
        source: str = "ui",
    ) -> GoalView:
        with self._factory() as session:
            goal = self._owned(session, user_id, goal_id)
            goal.name = name.strip() or goal.name
            goal.description = description.strip()
            goal.why_it_matters = why_it_matters.strip()
            if category in GOAL_CATEGORIES:
                goal.category = category
            if horizon in HORIZONS:
                goal.horizon = horizon
            goal.deadline = deadline
            if skills is not None:
                session.query(GoalSkill).filter_by(goal_id=goal.id).delete()
                for skill in _unique(skills):
                    session.add(GoalSkill(goal_id=goal.id, name=skill))
            session.commit()
        self._events.emit("GOAL_UPDATED", source, payload={"id": goal_id}, user_id=user_id)
        return self.get(user_id, goal_id, timezone=timezone)

    def complete(self, user_id: int, goal_id: int, *, timezone: str, source: str = "ui") -> GoalView:
        with self._factory() as session:
            goal = self._owned(session, user_id, goal_id)
            if goal.status != "completed":
                goal.status = "completed"
                goal.completed_at = utcnow()
                session.add(
                    TimelineEntry(
                        user_id=user_id,
                        goal_id=goal.id,
                        occurred_on=local_today(timezone),
                        title=f"Completed goal: {goal.name}",
                        kind="milestone",
                        source="system",
                    )
                )
                session.commit()
                emit = True
            else:
                emit = False
        if emit:
            self._events.emit("GOAL_COMPLETED", source, payload={"id": goal_id}, user_id=user_id)
        return self.get(user_id, goal_id, timezone=timezone)

    def add_milestone(self, user_id: int, goal_id: int, title: str, *, timezone: str, source: str = "ui") -> GoalView:
        text = title.strip()
        if not text:
            raise ParseError("Milestone title is required")
        with self._factory() as session:
            goal = self._owned(session, user_id, goal_id)
            order = len(goal.milestones)
            session.add(GoalMilestone(goal_id=goal.id, title=text, sort_order=order))
            session.commit()
        self._events.emit("GOAL_UPDATED", source, payload={"id": goal_id, "milestone": text}, user_id=user_id)
        return self.get(user_id, goal_id, timezone=timezone)

    def set_milestone(
        self,
        user_id: int,
        goal_id: int,
        milestone_id: int,
        *,
        completed: bool,
        timezone: str,
        source: str = "ui",
    ) -> GoalView:
        with self._factory() as session:
            self._owned(session, user_id, goal_id)
            row = session.query(GoalMilestone).filter_by(id=milestone_id, goal_id=goal_id).one_or_none()
            if row is None:
                raise ParseError("Milestone not found")
            row.completed_at = utcnow() if completed else None
            session.commit()
        self._events.emit(
            "GOAL_UPDATED",
            source,
            payload={"id": goal_id, "milestone_id": milestone_id, "completed": completed},
            user_id=user_id,
        )
        return self.get(user_id, goal_id, timezone=timezone)

    def _owned(self, session: Session, user_id: int, goal_id: int) -> Goal:
        goal = session.query(Goal).filter_by(id=goal_id, user_id=user_id).one_or_none()
        if goal is None:
            raise ParseError(f"Goal {goal_id} not found")
        return goal

    def _to_view(self, session: Session, goal: Goal, timezone: str) -> GoalView:
        milestones = [
            MilestoneView(
                id=item.id,
                title=item.title,
                due_date=item.due_date,
                completed=item.completed_at is not None,
                sort_order=item.sort_order,
            )
            for item in sorted(goal.milestones, key=lambda item: (item.sort_order, item.id))
        ]
        tasks = session.query(Task).filter_by(goal_id=goal.id).all()
        live_tasks = [task for task in tasks if task.status != "cancelled"]
        task_done = sum(1 for task in live_tasks if task.status == "completed")
        progress = goal_progress(
            sum(1 for item in milestones if item.completed),
            len(milestones),
            task_done,
            len(live_tasks),
        )
        return GoalView(
            id=goal.id,
            name=goal.name,
            description=goal.description,
            why_it_matters=goal.why_it_matters,
            category=goal.category,
            horizon=goal.horizon,
            status=goal.status,
            deadline=goal.deadline,
            skills=[item.name for item in goal.skills],
            milestones=milestones,
            progress=progress,
            open_task_count=sum(1 for task in live_tasks if task.status == "open"),
        )


def _unique(values: list[str]) -> list[str]:
    seen: set[str] = set()
    result: list[str] = []
    for raw in values:
        item = raw.strip()
        if not item:
            continue
        key = item.casefold()
        if key in seen:
            continue
        seen.add(key)
        result.append(item)
    return result
