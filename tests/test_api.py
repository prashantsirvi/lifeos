from __future__ import annotations

from fastapi.testclient import TestClient

from lifeos.core.context import LifeOSContext


def test_health(client: TestClient) -> None:
    response = client.get("/health")
    assert response.status_code == 200
    body = response.json()
    assert body["status"] == "ok"
    assert body["phase"] == 1
    assert body["subsystems"]["database"] == "online"


def test_dashboard_has_honest_empty_states(client: TestClient) -> None:
    response = client.get("/")
    assert response.status_code == 200
    text = response.text
    assert "What do I need to do?" in text
    assert "No open tasks" in text
    assert "not enough data" in text.lower()
    assert "Nothing to discover" in text


def test_profile_post_writes_event(client: TestClient, context: LifeOSContext) -> None:
    response = client.post(
        "/profile",
        data={
            "display_name": "Prash",
            "timezone": "Asia/Kolkata",
            "education": "College",
            "summary": "Local-first",
            "skills": "Python, SQL",
            "interests": "",
            "values": "honesty",
            "preferences": "",
            "strengths": "",
            "weaknesses": "",
            "career": "data science",
        },
        follow_redirects=False,
    )
    assert response.status_code == 303
    profile = context.profiles.get_profile(context.owner_id)
    assert profile.display_name == "Prash"
    assert "Python" in profile.attributes["skills"]
    events = client.get("/api/events").json()["events"]
    assert any(item["event_type"] == "PROFILE_UPDATED" for item in events)


def test_permission_toggle_roundtrip(client: TestClient, context: LifeOSContext) -> None:
    denied = client.post(
        "/permissions/pc.monitor.apps",
        data={"granted": "true"},
        follow_redirects=False,
    )
    assert denied.status_code == 303
    assert context.permissions.is_granted(context.owner_id, "pc.monitor.apps") is True
    missing = client.post(
        "/permissions/does.not.exist",
        data={"granted": "true"},
        follow_redirects=False,
    )
    assert missing.status_code == 404


def test_create_task_shows_on_dashboard(client, context: LifeOSContext) -> None:
    created = client.post("/tasks", data={"title": "Write tests", "priority": "high"}, follow_redirects=False)
    assert created.status_code == 303
    dashboard = client.get("/")
    assert "Write tests" in dashboard.text
    assert "No open tasks" not in dashboard.text

