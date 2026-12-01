from __future__ import annotations

import asyncio
import logging

from fastapi import APIRouter, Depends, Request, WebSocket, WebSocketDisconnect
from fastapi.responses import HTMLResponse, JSONResponse
from fastapi.templating import Jinja2Templates

from lifeos.api.deps import TEMPLATES_DIR, get_context
from lifeos.core.context import LifeOSContext
from lifeos.db.models import Event

logger = logging.getLogger(__name__)

router = APIRouter()
templates = Jinja2Templates(directory=str(TEMPLATES_DIR))


@router.get("/health")
def health(context: LifeOSContext = Depends(get_context)) -> dict:
    return {
        "status": "ok",
        "app": context.settings.app_name,
        "phase": context.phase,
        "subsystems": context.subsystems,
    }


@router.get("/api/events")
def list_events(context: LifeOSContext = Depends(get_context), limit: int = 40) -> JSONResponse:
    rows = [event.to_dict() for event in context.events.recent(limit=min(limit, 200))]
    return JSONResponse({"events": rows})


@router.get("/events", response_class=HTMLResponse)
def events_page(request: Request, context: LifeOSContext = Depends(get_context)) -> HTMLResponse:
    events = context.events.recent(limit=80)
    return templates.TemplateResponse(
        request=request,
        name="events.html",
        context={"active": "events", "events": events},
    )


@router.websocket("/ws/events")
async def event_socket(websocket: WebSocket) -> None:
    context: LifeOSContext = websocket.app.state.lifeos
    await websocket.accept()
    loop = asyncio.get_running_loop()
    queue: asyncio.Queue[dict] = asyncio.Queue(maxsize=256)

    def on_event(event: Event) -> None:
        try:
            loop.call_soon_threadsafe(queue.put_nowait, event.to_dict())
        except RuntimeError:
            logger.debug("Dropped event; websocket loop is closed")

    context.bus.subscribe(on_event)
    try:
        while True:
            payload = await queue.get()
            await websocket.send_json(payload)
    except WebSocketDisconnect:
        pass
    finally:
        context.bus.unsubscribe(on_event)
