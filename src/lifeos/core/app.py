from __future__ import annotations

import logging

from alembic import command
from alembic.config import Config
from sqlalchemy.engine import Engine
from sqlalchemy.orm import Session, sessionmaker

from lifeos.config import Settings
from lifeos.core.bus import EventBus
from lifeos.core.context import LifeOSContext
from lifeos.db import models as _models  # noqa: F401  — register models on Base.metadata
from lifeos.db import personal as _personal  # noqa: F401
from lifeos.db.base import Base
from lifeos.db.seed import mark_local_pc, seed_if_empty
from lifeos.db.session import engine_from_settings, session_factory
from lifeos.services.commands import CommandService
from lifeos.services.dashboard_service import DashboardService
from lifeos.services.event_service import EventService
from lifeos.services.focus_service import FocusService
from lifeos.services.goal_service import GoalService
from lifeos.services.habit_service import HabitService
from lifeos.services.permission_service import PermissionService
from lifeos.services.profile_service import ProfileService
from lifeos.services.task_service import TaskService
from lifeos.services.timeline_service import TimelineService

logger = logging.getLogger(__name__)


def run_migrations(settings: Settings) -> None:
    ini_path = settings.project_root / "alembic.ini"
    if not ini_path.exists():
        logger.warning("alembic.ini missing; skipping migrations")
        return
    config = Config(str(ini_path))
    config.set_main_option("sqlalchemy.url", settings.database_url)
    config.set_main_option("script_location", str(settings.project_root / "alembic"))
    command.upgrade(config, "head")


def create_schema(engine: Engine) -> None:
    Base.metadata.create_all(engine)


def bootstrap(
    settings: Settings,
    *,
    use_migrations: bool = True,
    emit_started: bool = True,
) -> LifeOSContext:
    """Build the database, seed the owner, and wire services."""
    engine = engine_from_settings(settings)
    if use_migrations:
        run_migrations(settings)
    else:
        create_schema(engine)

    factory: sessionmaker[Session] = session_factory(engine)
    with factory() as session:
        user = seed_if_empty(session)
        owner_id = user.id
        device = mark_local_pc(session, status="connected")
        device_id = device.id if device else None

    bus = EventBus()
    events = EventService(factory, bus)
    permissions = PermissionService(factory, events)
    profiles = ProfileService(factory, events)
    goals = GoalService(factory, events)
    tasks = TaskService(factory, events)
    habits = HabitService(factory, events)
    focus = FocusService(factory, events)
    timeline = TimelineService(factory, events)
    dashboard = DashboardService(factory, goals, tasks, habits, focus, timeline)
    commands = CommandService(dashboard, events)

    context = LifeOSContext(
        settings=settings,
        session_maker=factory,
        bus=bus,
        events=events,
        permissions=permissions,
        profiles=profiles,
        goals=goals,
        tasks=tasks,
        habits=habits,
        focus=focus,
        timeline=timeline,
        dashboard=dashboard,
        commands=commands,
        owner_id=owner_id,
        local_device_id=device_id,
        phase=1,
    )
    context.subsystems = {
        "config": "online",
        "database": "online",
        "event_bus": "online",
        "permissions": "online",
        "profile": "online",
        "personal_core": "online",
        "pc_agent": "standby",
        "android_agent": "offline",
        "insight_engine": "standby",
    }
    if emit_started:
        events.emit(
            "APP_STARTED",
            "core",
            payload={"phase": 1},
            user_id=owner_id,
            device_id=device_id,
        )
    return context


def shutdown(context: LifeOSContext) -> None:
    with context.session_maker() as session:
        mark_local_pc(session, status="offline")
    context.events.emit(
        "APP_STOPPED",
        "core",
        payload={"phase": 1},
        user_id=context.owner_id,
        device_id=context.local_device_id,
    )
