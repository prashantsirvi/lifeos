from __future__ import annotations

from sqlalchemy.orm import Session, sessionmaker

from lifeos.config import Settings
from lifeos.core.bus import EventBus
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


class LifeOSContext:
    """Composition root: the live objects the API and desktop shell share."""

    def __init__(
        self,
        settings: Settings,
        session_maker: sessionmaker[Session],
        bus: EventBus,
        events: EventService,
        permissions: PermissionService,
        profiles: ProfileService,
        goals: GoalService,
        tasks: TaskService,
        habits: HabitService,
        focus: FocusService,
        timeline: TimelineService,
        dashboard: DashboardService,
        commands: CommandService,
        owner_id: int,
        local_device_id: int | None,
        phase: int = 1,
    ) -> None:
        self.settings = settings
        self.session_maker = session_maker
        self.bus = bus
        self.events = events
        self.permissions = permissions
        self.profiles = profiles
        self.goals = goals
        self.tasks = tasks
        self.habits = habits
        self.focus = focus
        self.timeline = timeline
        self.dashboard = dashboard
        self.commands = commands
        self.owner_id = owner_id
        self.local_device_id = local_device_id
        self.phase = phase
        self.subsystems: dict[str, str] = {}

    def timezone(self) -> str:
        return self.profiles.get_profile(self.owner_id).timezone
