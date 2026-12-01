from __future__ import annotations

from lifeos.core.context import LifeOSContext


def test_empty_name_falls_back_to_user(context: LifeOSContext) -> None:
    data = context.profiles.update_profile(
        context.owner_id,
        display_name="   ",
        timezone="",
        education="",
        summary="",
        source="test",
    )
    assert data.display_name == "User"
    assert data.timezone == "Asia/Kolkata"


def test_attributes_are_structured_and_deduped(context: LifeOSContext) -> None:
    data = context.profiles.update_profile(
        context.owner_id,
        display_name="Prash",
        timezone="Asia/Kolkata",
        education="College",
        summary="Building LifeOS",
        attributes={
            "skills": ["Python", "python", " SQL ", "Python"],
            "values": ["honesty"],
        },
        source="test",
    )
    assert data.display_name == "Prash"
    assert data.attributes["skills"] == ["Python", "SQL"]
    assert data.attributes["values"] == ["honesty"]
    again = context.profiles.update_profile(
        context.owner_id,
        display_name="Prash",
        timezone="Asia/Kolkata",
        education="College",
        summary="Building LifeOS",
        attributes={"skills": ["Python", "FastAPI"], "values": ["honesty"]},
        source="test",
    )
    assert again.attributes["skills"] == ["Python", "FastAPI"]


def test_unchanged_profile_does_not_emit(context: LifeOSContext) -> None:
    context.profiles.update_profile(
        context.owner_id,
        display_name="Same",
        timezone="Asia/Kolkata",
        education="",
        summary="",
        attributes={"skills": ["Python"]},
        source="test",
    )
    before = len(context.events.recent(limit=50))
    context.profiles.update_profile(
        context.owner_id,
        display_name="Same",
        timezone="Asia/Kolkata",
        education="",
        summary="",
        attributes={"skills": ["Python"]},
        source="test",
    )
    after = len(context.events.recent(limit=50))
    assert after == before
