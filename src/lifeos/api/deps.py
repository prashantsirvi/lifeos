from __future__ import annotations

from pathlib import Path
from urllib.parse import quote

from fastapi import Request

from lifeos.core.context import LifeOSContext
from lifeos.services.parsing import ParseError

PACKAGE_ROOT = Path(__file__).resolve().parent.parent
UI_DIR = PACKAGE_ROOT / "ui"
TEMPLATES_DIR = UI_DIR / "templates"
STATIC_DIR = UI_DIR / "static"


def get_context(request: Request) -> LifeOSContext:
    return request.app.state.lifeos


def flash(request: Request) -> dict:
    return {
        "error": request.query_params.get("error"),
        "notice": request.query_params.get("notice"),
    }


def redirect_error(path: str, exc: Exception) -> str:
    message = str(exc) if isinstance(exc, ParseError) else "Something went wrong."
    return f"{path}?error={quote(message)}"
