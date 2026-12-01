from __future__ import annotations

from lifeos.config import load_settings
from lifeos.core.app import bootstrap
from lifeos.core.context import LifeOSContext
from lifeos.db.models import Device, Permission, User
from lifeos.db.seed import LOCAL_PC_KEY, seed_if_empty
from lifeos.services.permission_catalog import PERMISSION_CATALOG


def test_seed_creates_owner_permissions_and_pc(context: LifeOSContext) -> None:
    with context.session_maker() as session:
        users = session.query(User).all()
        assert len(users) == 1
        assert users[0].username == "owner"
        assert users[0].profile is not None
        codes = {row.code for row in session.query(Permission).all()}
        assert codes == {spec.code for spec in PERMISSION_CATALOG}
        assert all(row.granted is False for row in session.query(Permission).all())
        device = session.query(Device).filter_by(device_key=LOCAL_PC_KEY).one()
        assert device.device_type == "pc"
        assert device.status == "connected"


def test_seed_is_idempotent(context: LifeOSContext) -> None:
    with context.session_maker() as session:
        seed_if_empty(session)
        seed_if_empty(session)
        assert session.query(User).count() == 1
        assert session.query(Permission).count() == len(PERMISSION_CATALOG)


def test_migrations_create_schema(tmp_path) -> None:
    settings = load_settings(data_dir=tmp_path)
    migrated = bootstrap(settings, use_migrations=True, emit_started=False)
    with migrated.session_maker() as session:
        assert session.query(User).count() == 1
        assert session.query(Permission).count() == len(PERMISSION_CATALOG)
