from __future__ import annotations

from dataclasses import dataclass

from sqlalchemy.orm import Session, sessionmaker

from lifeos.db.models import Permission
from lifeos.services.event_service import EventService
from lifeos.services.permission_catalog import PERMISSION_CATALOG, PermissionSpec, spec_by_code


class UnknownPermissionError(ValueError):
    pass


@dataclass
class PermissionState:
    spec: PermissionSpec
    granted: bool


class PermissionService:
    def __init__(self, factory: sessionmaker[Session], events: EventService) -> None:
        self._factory = factory
        self._events = events

    def is_granted(self, user_id: int, code: str) -> bool:
        if spec_by_code(code) is None:
            raise UnknownPermissionError(code)
        with self._factory() as session:
            row = (
                session.query(Permission)
                .filter_by(user_id=user_id, code=code)
                .one_or_none()
            )
            return bool(row and row.granted)

    def require(self, user_id: int, code: str) -> None:
        if not self.is_granted(user_id, code):
            raise PermissionError(code)

    def list_for_user(self, user_id: int) -> list[PermissionState]:
        with self._factory() as session:
            rows = {row.code: row.granted for row in session.query(Permission).filter_by(user_id=user_id)}
        return [
            PermissionState(spec=spec, granted=bool(rows.get(spec.code, False)))
            for spec in PERMISSION_CATALOG
        ]

    def set_granted(self, user_id: int, code: str, granted: bool, *, source: str = "ui") -> PermissionState:
        spec = spec_by_code(code)
        if spec is None:
            raise UnknownPermissionError(code)
        with self._factory() as session:
            row = session.query(Permission).filter_by(user_id=user_id, code=code).one_or_none()
            if row is None:
                row = Permission(user_id=user_id, code=code, granted=granted)
                session.add(row)
            else:
                row.granted = granted
            session.commit()
        self._events.emit(
            "PERMISSION_CHANGED",
            source,
            payload={"code": code, "granted": granted},
            user_id=user_id,
        )
        return PermissionState(spec=spec, granted=granted)
