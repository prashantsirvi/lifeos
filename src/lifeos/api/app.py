from __future__ import annotations

from fastapi import FastAPI
from fastapi.staticfiles import StaticFiles

from lifeos.api.deps import STATIC_DIR
from lifeos.api.routes import events, pages, permissions, personal, profile
from lifeos.core.context import LifeOSContext


def create_fastapi_app(context: LifeOSContext) -> FastAPI:
    app = FastAPI(
        title="LifeOS Core",
        version="0.1.0",
        description="Local-first LifeOS HTTP core. Bound to localhost by default.",
    )
    app.state.lifeos = context
    app.mount("/static", StaticFiles(directory=str(STATIC_DIR)), name="static")
    app.include_router(events.router)
    app.include_router(pages.router)
    app.include_router(profile.router)
    app.include_router(permissions.router)
    app.include_router(personal.router)
    return app
