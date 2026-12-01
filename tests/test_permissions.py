from __future__ import annotations

import pytest

from lifeos.core.context import LifeOSContext
from lifeos.services.permission_service import UnknownPermissionError


def test_permissions_default_deny(context: LifeOSContext) -> None:
    assert context.permissions.is_granted(context.owner_id, "pc.monitor.apps") is False
    with pytest.raises(PermissionError):
        context.permissions.require(context.owner_id, "pc.monitor.apps")


def test_grant_and_revoke_emits_event(context: LifeOSContext) -> None:
    state = context.permissions.set_granted(context.owner_id, "pc.monitor.idle", True, source="test")
    assert state.granted is True
    assert context.permissions.is_granted(context.owner_id, "pc.monitor.idle") is True
    context.permissions.set_granted(context.owner_id, "pc.monitor.idle", False, source="test")
    assert context.permissions.is_granted(context.owner_id, "pc.monitor.idle") is False
    types = [event.event_type for event in context.events.recent(limit=10)]
    assert types.count("PERMISSION_CHANGED") >= 2


def test_unknown_permission_rejected(context: LifeOSContext) -> None:
    with pytest.raises(UnknownPermissionError):
        context.permissions.is_granted(context.owner_id, "not.a.real.permission")
    with pytest.raises(UnknownPermissionError):
        context.permissions.set_granted(context.owner_id, "not.a.real.permission", True)


def test_list_includes_catalog(context: LifeOSContext) -> None:
    items = context.permissions.list_for_user(context.owner_id)
    assert len(items) == 8
    assert {item.spec.code for item in items} >= {"pc.control.power", "android.pair", "data.export"}
