from __future__ import annotations

from collections import defaultdict

from fastapi import APIRouter, Depends, Form, HTTPException, Request
from fastapi.responses import HTMLResponse, RedirectResponse
from fastapi.templating import Jinja2Templates

from lifeos.api.deps import TEMPLATES_DIR, get_context
from lifeos.core.context import LifeOSContext
from lifeos.services.permission_service import UnknownPermissionError

router = APIRouter()
templates = Jinja2Templates(directory=str(TEMPLATES_DIR))


@router.get("/permissions", response_class=HTMLResponse)
def permissions_page(request: Request, context: LifeOSContext = Depends(get_context)) -> HTMLResponse:
    items = context.permissions.list_for_user(context.owner_id)
    grouped: dict[str, list] = defaultdict(list)
    for item in items:
        grouped[item.spec.category].append(item)
    return templates.TemplateResponse(
        request=request,
        name="permissions.html",
        context={
            "active": "permissions",
            "grouped": dict(grouped),
            "saved": request.query_params.get("saved") == "1",
        },
    )


@router.post("/permissions/{code}")
def set_permission(
    code: str,
    granted: str = Form(...),
    context: LifeOSContext = Depends(get_context),
) -> RedirectResponse:
    flag = granted.lower() in {"1", "true", "on", "yes"}
    try:
        context.permissions.set_granted(context.owner_id, code, flag, source="ui")
    except UnknownPermissionError as exc:
        raise HTTPException(status_code=404, detail=f"Unknown permission: {exc}") from exc
    return RedirectResponse("/permissions?saved=1", status_code=303)
