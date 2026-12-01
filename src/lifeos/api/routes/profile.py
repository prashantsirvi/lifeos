from __future__ import annotations

from fastapi import APIRouter, Depends, Form, Request
from fastapi.responses import HTMLResponse, RedirectResponse
from fastapi.templating import Jinja2Templates

from lifeos.api.deps import TEMPLATES_DIR, flash, get_context
from lifeos.core.context import LifeOSContext
from lifeos.services.profile_service import ATTRIBUTE_CATEGORIES, parse_list_field

router = APIRouter()
templates = Jinja2Templates(directory=str(TEMPLATES_DIR))


@router.get("/profile", response_class=HTMLResponse)
def profile_page(request: Request, context: LifeOSContext = Depends(get_context)) -> HTMLResponse:
    profile = context.profiles.get_profile(context.owner_id)
    tz = profile.timezone
    return templates.TemplateResponse(
        request=request,
        name="profile.html",
        context={
            "active": "profile",
            **flash(request),
            "profile": profile,
            "categories": ATTRIBUTE_CATEGORIES,
            "saved": request.query_params.get("saved") == "1",
            "goals": context.goals.list_goals(context.owner_id, timezone=tz, status="active"),
            "focus_today": context.dashboard.snapshot(context.owner_id, tz).focus_today,
        },
    )


@router.post("/profile")
def save_profile(
    context: LifeOSContext = Depends(get_context),
    display_name: str = Form(""),
    timezone: str = Form("Asia/Kolkata"),
    education: str = Form(""),
    summary: str = Form(""),
    skills: str = Form(""),
    interests: str = Form(""),
    values: str = Form(""),
    preferences: str = Form(""),
    strengths: str = Form(""),
    weaknesses: str = Form(""),
    career: str = Form(""),
) -> RedirectResponse:
    context.profiles.update_profile(
        context.owner_id,
        display_name=display_name,
        timezone=timezone,
        education=education,
        summary=summary,
        attributes={
            "skills": parse_list_field(skills),
            "interests": parse_list_field(interests),
            "values": parse_list_field(values),
            "preferences": parse_list_field(preferences),
            "strengths": parse_list_field(strengths),
            "weaknesses": parse_list_field(weaknesses),
            "career": parse_list_field(career),
        },
        source="ui",
    )
    return RedirectResponse("/profile?saved=1", status_code=303)
