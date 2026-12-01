from __future__ import annotations

from sqlalchemy.orm import Session, sessionmaker

from lifeos.core.clock import local_today
from lifeos.db.personal import Goal, Habit, HabitLog
from lifeos.services.event_service import EventService
from lifeos.services.metrics import daily_consistency, daily_streak, weekly_consistency, weekly_streak
from lifeos.services.parsing import ParseError, parse_cadence
from lifeos.services.views import HabitView, Metric


class HabitService:
    def __init__(self, factory: sessionmaker[Session], events: EventService) -> None:
        self._factory = factory
        self._events = events

    def list_habits(self, user_id: int, *, timezone: str, active_only: bool = True) -> list[HabitView]:
        today = local_today(timezone)
        with self._factory() as session:
            query = session.query(Habit).filter_by(user_id=user_id)
            if active_only:
                query = query.filter_by(active=True)
            rows = query.order_by(Habit.id.asc()).all()
            return [self._to_view(session, row, today) for row in rows]

    def get(self, user_id: int, habit_id: int, *, timezone: str) -> HabitView:
        today = local_today(timezone)
        with self._factory() as session:
            habit = self._owned(session, user_id, habit_id)
            return self._to_view(session, habit, today)

    def create(
        self,
        user_id: int,
        *,
        name: str,
        description: str = "",
        cadence: str = "daily",
        goal_id: int | None = None,
        timezone: str,
        source: str = "ui",
    ) -> HabitView:
        title = name.strip()
        if not title:
            raise ParseError("Habit name is required")
        cadence = parse_cadence(cadence)
        with self._factory() as session:
            if goal_id is not None:
                if session.query(Goal).filter_by(id=goal_id, user_id=user_id).one_or_none() is None:
                    raise ParseError(f"Goal {goal_id} not found")
            habit = Habit(
                user_id=user_id,
                goal_id=goal_id,
                name=title,
                description=description.strip(),
                cadence=cadence,
                active=True,
            )
            session.add(habit)
            session.commit()
            habit_id = habit.id
        self._events.emit("HABIT_CREATED", source, payload={"id": habit_id, "name": title}, user_id=user_id)
        return self.get(user_id, habit_id, timezone=timezone)

    def check(self, user_id: int, habit_id: int, *, timezone: str, source: str = "ui") -> HabitView:
        today = local_today(timezone)
        created = False
        with self._factory() as session:
            habit = self._owned(session, user_id, habit_id)
            existing = session.query(HabitLog).filter_by(habit_id=habit.id, occurred_on=today).one_or_none()
            if existing is None:
                session.add(HabitLog(habit_id=habit.id, occurred_on=today))
                session.commit()
                created = True
        if created:
            self._events.emit(
                "HABIT_CHECKED",
                source,
                payload={"id": habit_id, "on": str(today)},
                user_id=user_id,
            )
        return self.get(user_id, habit_id, timezone=timezone)

    def archive(self, user_id: int, habit_id: int, *, timezone: str, source: str = "ui") -> HabitView:
        with self._factory() as session:
            habit = self._owned(session, user_id, habit_id)
            habit.active = False
            session.commit()
        self._events.emit("HABIT_ARCHIVED", source, payload={"id": habit_id}, user_id=user_id)
        return self.get(user_id, habit_id, timezone=timezone)

    def _owned(self, session: Session, user_id: int, habit_id: int) -> Habit:
        habit = session.query(Habit).filter_by(id=habit_id, user_id=user_id).one_or_none()
        if habit is None:
            raise ParseError(f"Habit {habit_id} not found")
        return habit

    def _to_view(self, session: Session, habit: Habit, today) -> HabitView:
        days = {log.occurred_on for log in habit.logs}
        if habit.cadence == "weekly":
            streak_value = weekly_streak(days, today)
            streak = Metric(
                key="streak",
                label="Weekly streak",
                value=streak_value,
                display=f"{streak_value} week(s)",
                formula="Consecutive ISO weeks with ≥1 log, ending this week or last week.",
                observation=f"CALCULATION: {streak_value} consecutive week(s).",
            )
            consistency = weekly_consistency(days, today)
        else:
            streak_value = daily_streak(days, today)
            streak = Metric(
                key="streak",
                label="Daily streak",
                value=streak_value,
                display=f"{streak_value} day(s)",
                formula="Consecutive calendar days ending today, or yesterday if today is not logged yet.",
                observation=f"CALCULATION: {streak_value} consecutive day(s).",
            )
            consistency = daily_consistency(days, today)
        goal_name = None
        if habit.goal_id:
            goal = session.get(Goal, habit.goal_id)
            goal_name = goal.name if goal else None
        return HabitView(
            id=habit.id,
            name=habit.name,
            description=habit.description,
            cadence=habit.cadence,
            active=habit.active,
            goal_id=habit.goal_id,
            goal_name=goal_name,
            checked_today=today in days,
            streak=streak,
            consistency=consistency,
        )
