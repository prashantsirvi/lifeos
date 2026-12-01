from __future__ import annotations

import re
from dataclasses import dataclass, field

from sqlalchemy.orm import Session, sessionmaker

from lifeos.db.base import utcnow
from lifeos.db.models import Profile, ProfileAttribute, User
from lifeos.services.event_service import EventService

ATTRIBUTE_CATEGORIES = (
    "skills",
    "interests",
    "values",
    "preferences",
    "strengths",
    "weaknesses",
    "career",
)


def _slug(text: str) -> str:
    slug = re.sub(r"[^a-z0-9]+", "-", text.strip().lower())
    return slug.strip("-")[:120] or "item"


@dataclass
class ProfileData:
    user_id: int
    display_name: str
    timezone: str
    education: str
    summary: str
    attributes: dict[str, list[str]] = field(default_factory=dict)

    def joined(self, category: str) -> str:
        return ", ".join(self.attributes.get(category, []))


class ProfileService:
    def __init__(self, factory: sessionmaker[Session], events: EventService) -> None:
        self._factory = factory
        self._events = events

    def get_owner(self) -> User:
        with self._factory() as session:
            user = session.query(User).filter_by(username="owner").one()
            session.expunge(user)
            return user

    def get_profile(self, user_id: int) -> ProfileData:
        with self._factory() as session:
            profile = session.query(Profile).filter_by(user_id=user_id).one()
            grouped: dict[str, list[str]] = {category: [] for category in ATTRIBUTE_CATEGORIES}
            attrs = (
                session.query(ProfileAttribute)
                .filter_by(profile_id=profile.id)
                .order_by(ProfileAttribute.id.asc())
                .all()
            )
            for attr in attrs:
                grouped.setdefault(attr.category, []).append(attr.value or attr.key)
            return ProfileData(
                user_id=user_id,
                display_name=profile.display_name,
                timezone=profile.timezone,
                education=profile.education,
                summary=profile.summary,
                attributes=grouped,
            )

    def update_profile(
        self,
        user_id: int,
        *,
        display_name: str,
        timezone: str,
        education: str,
        summary: str,
        attributes: dict[str, list[str]] | None = None,
        source: str = "ui",
    ) -> ProfileData:
        changed: list[str] = []
        with self._factory() as session:
            profile = session.query(Profile).filter_by(user_id=user_id).one()
            mapping = {
                "display_name": display_name.strip() or "User",
                "timezone": timezone.strip() or "Asia/Kolkata",
                "education": education.strip(),
                "summary": summary.strip(),
            }
            for field_name, value in mapping.items():
                if getattr(profile, field_name) != value:
                    setattr(profile, field_name, value)
                    changed.append(field_name)
            profile.updated_at = utcnow()

            if attributes is not None:
                incoming = {
                    category: _unique_keep_order(values)
                    for category, values in attributes.items()
                    if category in ATTRIBUTE_CATEGORIES
                }
                for category, cleaned in incoming.items():
                    existing = [attr.value for attr in profile.attributes if attr.category == category]
                    if existing != cleaned:
                        changed.append(category)
                for attr in list(profile.attributes):
                    if attr.category in incoming:
                        session.delete(attr)
                session.flush()
                for category, cleaned in incoming.items():
                    used_keys: set[str] = set()
                    for item in cleaned:
                        key = _slug(item)
                        candidate = key
                        suffix = 2
                        while candidate in used_keys:
                            candidate = f"{key}-{suffix}"
                            suffix += 1
                        used_keys.add(candidate)
                        session.add(
                            ProfileAttribute(
                                profile_id=profile.id,
                                category=category,
                                key=candidate,
                                value=item,
                                source="user",
                            )
                        )
            session.commit()

        if changed:
            self._events.emit(
                "PROFILE_UPDATED",
                source,
                payload={"fields": changed},
                user_id=user_id,
            )
        return self.get_profile(user_id)


def _unique_keep_order(values: list[str]) -> list[str]:
    seen: set[str] = set()
    result: list[str] = []
    for raw in values:
        item = raw.strip()
        if not item:
            continue
        marker = item.casefold()
        if marker in seen:
            continue
        seen.add(marker)
        result.append(item)
    return result


def parse_list_field(raw: str) -> list[str]:
    parts = re.split(r"[,;\n]+", raw or "")
    return _unique_keep_order(parts)
