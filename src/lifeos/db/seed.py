from __future__ import annotations

import socket

from sqlalchemy.orm import Session

from lifeos.db.base import utcnow
from lifeos.db.models import Device, Permission, Profile, Setting, User
from lifeos.services.permission_catalog import PERMISSION_CATALOG

OWNER_USERNAME = "owner"
LOCAL_PC_KEY = "this-pc"


def seed_if_empty(session: Session) -> User:
    user = session.query(User).filter_by(username=OWNER_USERNAME).one_or_none()
    if user is None:
        user = User(username=OWNER_USERNAME)
        session.add(user)
        session.flush()

        profile = Profile(
            user_id=user.id,
            display_name="User",
            timezone="Asia/Kolkata",
        )
        session.add(profile)

    existing_codes = {
        row.code for row in session.query(Permission).filter_by(user_id=user.id).all()
    }
    for spec in PERMISSION_CATALOG:
        if spec.code not in existing_codes:
            session.add(Permission(user_id=user.id, code=spec.code, granted=False))

    device = session.query(Device).filter_by(device_key=LOCAL_PC_KEY).one_or_none()
    if device is None:
        device = Device(
            device_key=LOCAL_PC_KEY,
            name=socket.gethostname() or "This PC",
            device_type="pc",
            status="offline",
        )
        session.add(device)

    if session.get(Setting, "install_phase") is None:
        session.add(Setting(key="install_phase", value="1"))
    else:
        session.get(Setting, "install_phase").value = "1"

    session.commit()
    session.refresh(user)
    return user


def mark_local_pc(session: Session, *, status: str) -> Device | None:
    device = session.query(Device).filter_by(device_key=LOCAL_PC_KEY).one_or_none()
    if device is None:
        return None
    device.status = status
    device.last_seen = utcnow()
    session.commit()
    return device
