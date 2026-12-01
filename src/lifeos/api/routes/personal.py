from __future__ import annotations

from fastapi import APIRouter, Depends, Form, Request
from fastapi.responses import HTMLResponse, RedirectResponse
from fastapi.templating import Jinja2Templates

from lifeos.api.deps import TEMPLATES_DIR, flash, get_context, redirect_error
from lifeos.core.context import LifeOSContext
from lifeos.services.parsing import ParseError, optional_int, parse_date, parse_positive_int

router = APIRouter()
templates = Jinja2Templates(directory=str(TEMPLATES_DIR))


def _tz(context: LifeOSContext) -> str:
    return context.timezone()


@router.get("/goals", response_class=HTMLResponse)
def goals_page(request: Request, context: LifeOSContext = Depends(get_context)) -> HTMLResponse:
    tz = _tz(context)
    return templates.TemplateResponse(
        request=request,
        name="goals.html",
        context={
            "active": "goals",
            **flash(request),
            "goals": context.goals.list_goals(context.owner_id, timezone=tz),
        },
    )


@router.post("/goals")
def create_goal(
    context: LifeOSContext = Depends(get_context),
    name: str = Form(""),
    description: str = Form(""),
    why_it_matters: str = Form(""),
    category: str = Form("personal"),
    horizon: str = Form("short-term"),
    deadline: str = Form(""),
    skills: str = Form(""),
) -> RedirectResponse:
    try:
        context.goals.create(
            context.owner_id,
            name=name,
            description=description,
            why_it_matters=why_it_matters,
            category=category,
            horizon=horizon,
            deadline=parse_date(deadline),
            skills=[part.strip() for part in skills.split(",")],
            timezone=_tz(context),
        )
    except ParseError as exc:
        return RedirectResponse(redirect_error("/goals", exc), status_code=303)
    return RedirectResponse("/goals?notice=Goal+created", status_code=303)


@router.get("/goals/{goal_id}", response_class=HTMLResponse)
def goal_detail(goal_id: int, request: Request, context: LifeOSContext = Depends(get_context)) -> HTMLResponse:
    try:
        goal = context.goals.get(context.owner_id, goal_id, timezone=_tz(context))
    except ParseError as exc:
        return RedirectResponse(redirect_error("/goals", exc), status_code=303)
    tasks = context.tasks.list_tasks(context.owner_id, timezone=_tz(context), goal_id=goal_id, status="all")
    return templates.TemplateResponse(
        request=request,
        name="goal_detail.html",
        context={"active": "goals", **flash(request), "goal": goal, "tasks": tasks},
    )


@router.post("/goals/{goal_id}")
def update_goal(
    goal_id: int,
    context: LifeOSContext = Depends(get_context),
    name: str = Form(""),
    description: str = Form(""),
    why_it_matters: str = Form(""),
    category: str = Form("personal"),
    horizon: str = Form("short-term"),
    deadline: str = Form(""),
    skills: str = Form(""),
) -> RedirectResponse:
    try:
        context.goals.update(
            context.owner_id,
            goal_id,
            name=name,
            description=description,
            why_it_matters=why_it_matters,
            category=category,
            horizon=horizon,
            deadline=parse_date(deadline),
            skills=[part.strip() for part in skills.split(",")],
            timezone=_tz(context),
        )
    except ParseError as exc:
        return RedirectResponse(redirect_error(f"/goals/{goal_id}", exc), status_code=303)
    return RedirectResponse(f"/goals/{goal_id}?notice=Saved", status_code=303)


@router.post("/goals/{goal_id}/complete")
def complete_goal(goal_id: int, context: LifeOSContext = Depends(get_context)) -> RedirectResponse:
    try:
        context.goals.complete(context.owner_id, goal_id, timezone=_tz(context))
    except ParseError as exc:
        return RedirectResponse(redirect_error("/goals", exc), status_code=303)
    return RedirectResponse(f"/goals/{goal_id}?notice=Goal+completed", status_code=303)


@router.post("/goals/{goal_id}/milestones")
def add_milestone(
    goal_id: int,
    title: str = Form(""),
    context: LifeOSContext = Depends(get_context),
) -> RedirectResponse:
    try:
        context.goals.add_milestone(context.owner_id, goal_id, title, timezone=_tz(context))
    except ParseError as exc:
        return RedirectResponse(redirect_error(f"/goals/{goal_id}", exc), status_code=303)
    return RedirectResponse(f"/goals/{goal_id}?notice=Milestone+added", status_code=303)


@router.post("/goals/{goal_id}/milestones/{milestone_id}")
def toggle_milestone(
    goal_id: int,
    milestone_id: int,
    completed: str = Form("true"),
    context: LifeOSContext = Depends(get_context),
) -> RedirectResponse:
    flag = completed.lower() in {"1", "true", "on", "yes"}
    try:
        context.goals.set_milestone(
            context.owner_id, goal_id, milestone_id, completed=flag, timezone=_tz(context)
        )
    except ParseError as exc:
        return RedirectResponse(redirect_error(f"/goals/{goal_id}", exc), status_code=303)
    return RedirectResponse(f"/goals/{goal_id}", status_code=303)


@router.get("/tasks", response_class=HTMLResponse)
def tasks_page(
    request: Request,
    context: LifeOSContext = Depends(get_context),
    status: str = "open",
    q: str = "",
    sort: str = "due",
    goal_id: str = "",
) -> HTMLResponse:
    tz = _tz(context)
    gid = optional_int(goal_id)
    tasks = context.tasks.list_tasks(
        context.owner_id, timezone=tz, status=status, query=q or None, sort=sort, goal_id=gid
    )
    return templates.TemplateResponse(
        request=request,
        name="tasks.html",
        context={
            "active": "tasks",
            **flash(request),
            "tasks": tasks,
            "goals": context.goals.list_goals(context.owner_id, timezone=tz),
            "status": status,
            "q": q,
            "sort": sort,
            "goal_id": goal_id,
        },
    )


@router.post("/tasks")
def create_task(
    context: LifeOSContext = Depends(get_context),
    title: str = Form(""),
    notes: str = Form(""),
    priority: str = Form("medium"),
    category: str = Form(""),
    due_date: str = Form(""),
    goal_id: str = Form(""),
    recurrence: str = Form("none"),
) -> RedirectResponse:
    try:
        context.tasks.create(
            context.owner_id,
            title=title,
            notes=notes,
            priority=priority,
            category=category,
            due_date=parse_date(due_date),
            goal_id=optional_int(goal_id),
            recurrence=recurrence,
            timezone=_tz(context),
        )
    except ParseError as exc:
        return RedirectResponse(redirect_error("/tasks", exc), status_code=303)
    return RedirectResponse("/tasks?notice=Task+created", status_code=303)


@router.post("/tasks/{task_id}/complete")
def complete_task(task_id: int, context: LifeOSContext = Depends(get_context)) -> RedirectResponse:
    try:
        context.tasks.complete(context.owner_id, task_id, timezone=_tz(context))
    except ParseError as exc:
        return RedirectResponse(redirect_error("/tasks", exc), status_code=303)
    return RedirectResponse("/tasks?notice=Task+completed", status_code=303)


@router.post("/tasks/{task_id}/postpone")
def postpone_task(task_id: int, context: LifeOSContext = Depends(get_context)) -> RedirectResponse:
    try:
        context.tasks.postpone(context.owner_id, task_id, timezone=_tz(context))
    except ParseError as exc:
        return RedirectResponse(redirect_error("/tasks", exc), status_code=303)
    return RedirectResponse("/tasks?notice=Task+postponed", status_code=303)


@router.post("/tasks/{task_id}/delete")
def delete_task(task_id: int, context: LifeOSContext = Depends(get_context)) -> RedirectResponse:
    try:
        context.tasks.delete(context.owner_id, task_id)
    except ParseError as exc:
        return RedirectResponse(redirect_error("/tasks", exc), status_code=303)
    return RedirectResponse("/tasks?notice=Task+deleted", status_code=303)


@router.get("/habits", response_class=HTMLResponse)
def habits_page(request: Request, context: LifeOSContext = Depends(get_context)) -> HTMLResponse:
    tz = _tz(context)
    return templates.TemplateResponse(
        request=request,
        name="habits.html",
        context={
            "active": "habits",
            **flash(request),
            "habits": context.habits.list_habits(context.owner_id, timezone=tz),
            "goals": context.goals.list_goals(context.owner_id, timezone=tz),
        },
    )


@router.post("/habits")
def create_habit(
    context: LifeOSContext = Depends(get_context),
    name: str = Form(""),
    description: str = Form(""),
    cadence: str = Form("daily"),
    goal_id: str = Form(""),
) -> RedirectResponse:
    try:
        context.habits.create(
            context.owner_id,
            name=name,
            description=description,
            cadence=cadence,
            goal_id=optional_int(goal_id),
            timezone=_tz(context),
        )
    except ParseError as exc:
        return RedirectResponse(redirect_error("/habits", exc), status_code=303)
    return RedirectResponse("/habits?notice=Habit+created", status_code=303)


@router.post("/habits/{habit_id}/check")
def check_habit(habit_id: int, context: LifeOSContext = Depends(get_context)) -> RedirectResponse:
    try:
        context.habits.check(context.owner_id, habit_id, timezone=_tz(context))
    except ParseError as exc:
        return RedirectResponse(redirect_error("/habits", exc), status_code=303)
    return RedirectResponse("/habits?notice=Habit+checked", status_code=303)


@router.get("/focus", response_class=HTMLResponse)
def focus_page(request: Request, context: LifeOSContext = Depends(get_context)) -> HTMLResponse:
    tz = _tz(context)
    return templates.TemplateResponse(
        request=request,
        name="focus.html",
        context={
            "active": "focus",
            **flash(request),
            "running": context.focus.running(context.owner_id, timezone=tz),
            "history": context.focus.recent(context.owner_id, timezone=tz),
            "tasks": context.tasks.list_tasks(context.owner_id, timezone=tz, status="open"),
            "goals": context.goals.list_goals(context.owner_id, timezone=tz),
        },
    )


@router.post("/focus/start")
def start_focus(
    context: LifeOSContext = Depends(get_context),
    planned_minutes: str = Form("25"),
    task_id: str = Form(""),
    goal_id: str = Form(""),
) -> RedirectResponse:
    try:
        context.focus.start(
            context.owner_id,
            planned_minutes=parse_positive_int(planned_minutes, 25, name="minutes"),
            task_id=optional_int(task_id),
            goal_id=optional_int(goal_id),
            timezone=_tz(context),
        )
    except ParseError as exc:
        return RedirectResponse(redirect_error("/focus", exc), status_code=303)
    return RedirectResponse("/focus?notice=Focus+started", status_code=303)


@router.post("/focus/stop")
def stop_focus(context: LifeOSContext = Depends(get_context), aborted: str = Form("false")) -> RedirectResponse:
    try:
        context.focus.stop(
            context.owner_id,
            timezone=_tz(context),
            aborted=aborted.lower() in {"1", "true", "on", "yes"},
        )
    except ParseError as exc:
        return RedirectResponse(redirect_error("/focus", exc), status_code=303)
    return RedirectResponse("/focus?notice=Focus+ended", status_code=303)


@router.post("/focus/interrupt")
def interrupt_focus(context: LifeOSContext = Depends(get_context)) -> RedirectResponse:
    try:
        context.focus.interrupt(context.owner_id, timezone=_tz(context))
    except ParseError as exc:
        return RedirectResponse(redirect_error("/focus", exc), status_code=303)
    return RedirectResponse("/focus?notice=Interruption+logged", status_code=303)


@router.get("/timeline", response_class=HTMLResponse)
def timeline_page(request: Request, context: LifeOSContext = Depends(get_context)) -> HTMLResponse:
    tz = _tz(context)
    return templates.TemplateResponse(
        request=request,
        name="timeline.html",
        context={
            "active": "timeline",
            **flash(request),
            "years": context.timeline.grouped_by_year(context.owner_id),
            "goals": context.goals.list_goals(context.owner_id, timezone=tz),
        },
    )


@router.post("/timeline")
def add_timeline(
    context: LifeOSContext = Depends(get_context),
    title: str = Form(""),
    body: str = Form(""),
    occurred_on: str = Form(""),
    kind: str = Form("event"),
    goal_id: str = Form(""),
) -> RedirectResponse:
    try:
        context.timeline.add(
            context.owner_id,
            title=title,
            body=body,
            occurred_on=parse_date(occurred_on),
            kind=kind,
            goal_id=optional_int(goal_id),
            timezone=_tz(context),
        )
    except ParseError as exc:
        return RedirectResponse(redirect_error("/timeline", exc), status_code=303)
    return RedirectResponse("/timeline?notice=Entry+added", status_code=303)


@router.get("/console", response_class=HTMLResponse)
def console_page(request: Request, context: LifeOSContext = Depends(get_context)) -> HTMLResponse:
    return templates.TemplateResponse(
        request=request,
        name="console.html",
        context={"active": "console", **flash(request), "output": request.query_params.get("output", "")},
    )


@router.post("/console")
def run_command(
    request: Request,
    context: LifeOSContext = Depends(get_context),
    line: str = Form(""),
    next: str = Form("/console"),
) -> RedirectResponse:
    result = context.commands.execute(context.owner_id, line, timezone=_tz(context), source="console")
    target = next if next.startswith("/") else "/console"
    if target.startswith("/console"):
        from urllib.parse import quote

        flag = "notice" if result.ok else "error"
        return RedirectResponse(
            f"/console?{flag}={quote(result.message.splitlines()[0][:180])}&output={quote(result.message[:2000])}",
            status_code=303,
        )
    if result.ok:
        return RedirectResponse(f"{target}?notice={quote_first(result.message)}", status_code=303)
    return RedirectResponse(redirect_error(target, ParseError(result.message)), status_code=303)


def quote_first(message: str) -> str:
    from urllib.parse import quote

    return quote(message.splitlines()[0][:180])
