from __future__ import annotations

from fastapi import APIRouter, Depends, Request
from fastapi.responses import HTMLResponse
from fastapi.templating import Jinja2Templates

from lifeos.api.deps import TEMPLATES_DIR, flash, get_context
from lifeos.core.clock import local_now
from lifeos.core.context import LifeOSContext
from lifeos.db.models import Device
from lifeos.db.seed import LOCAL_PC_KEY

router = APIRouter()
templates = Jinja2Templates(directory=str(TEMPLATES_DIR))


def _greeting(timezone_name: str) -> str:
    hour = local_now(timezone_name).hour
    if hour < 5:
        return "Good night"
    if hour < 12:
        return "Good morning"
    if hour < 17:
        return "Good afternoon"
    return "Good evening"


def _devices(context: LifeOSContext) -> list[Device]:
    with context.session_maker() as session:
        rows = session.query(Device).order_by(Device.device_type.asc(), Device.name.asc()).all()
        session.expunge_all()
        return rows


@router.get("/", response_class=HTMLResponse)
def dashboard(request: Request, context: LifeOSContext = Depends(get_context)) -> HTMLResponse:
    profile = context.profiles.get_profile(context.owner_id)
    snapshot = context.dashboard.snapshot(context.owner_id, profile.timezone)
    events = context.events.recent(limit=25)
    permissions = context.permissions.list_for_user(context.owner_id)
    granted = sum(1 for item in permissions if item.granted)
    devices = _devices(context)
    pc = next((item for item in devices if item.device_key == LOCAL_PC_KEY), None)
    phone = next((item for item in devices if item.device_type == "android"), None)
    return templates.TemplateResponse(
        request=request,
        name="dashboard.html",
        context={
            "active": "dashboard",
            **flash(request),
            "profile": profile,
            "greeting": _greeting(profile.timezone),
            "snapshot": snapshot,
            "events": events,
            "granted_count": granted,
            "permission_count": len(permissions),
            "devices": devices,
            "pc": pc,
            "phone": phone,
            "subsystems": context.subsystems,
            "core_host": context.settings.host,
            "core_port": context.settings.port,
        },
    )
