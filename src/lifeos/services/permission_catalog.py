from __future__ import annotations

from dataclasses import dataclass


@dataclass(frozen=True)
class PermissionSpec:
    code: str
    label: str
    category: str
    description: str
    risk: str
    kind: str


PERMISSION_CATALOG: tuple[PermissionSpec, ...] = (
    PermissionSpec(
        code="pc.monitor.apps",
        label="Application usage",
        category="Observation",
        description="Watch which applications are active on this PC.",
        risk="LOW",
        kind="observation",
    ),
    PermissionSpec(
        code="pc.monitor.idle",
        label="Idle time",
        category="Observation",
        description="Record when this PC is idle or away.",
        risk="LOW",
        kind="observation",
    ),
    PermissionSpec(
        code="pc.monitor.files",
        label="File activity",
        category="Observation",
        description="Record file create, move, and delete signals.",
        risk="MEDIUM",
        kind="observation",
    ),
    PermissionSpec(
        code="pc.control.apps",
        label="Open applications",
        category="Device control",
        description="Open supported applications on this PC.",
        risk="LOW",
        kind="device",
    ),
    PermissionSpec(
        code="pc.control.power",
        label="Power actions",
        category="Device control",
        description="Shutdown or restart this PC. Always requires confirmation.",
        risk="HIGH",
        kind="device",
    ),
    PermissionSpec(
        code="android.pair",
        label="Pair Android agent",
        category="Communication",
        description="Allow a phone to pair with this LifeOS core.",
        risk="MEDIUM",
        kind="communication",
    ),
    PermissionSpec(
        code="assistant.proactive",
        label="Proactive assistant",
        category="Assistant",
        description="Allow LifeOS to notify you without being asked.",
        risk="LOW",
        kind="assistant",
    ),
    PermissionSpec(
        code="data.export",
        label="Export data",
        category="Data",
        description="Export a copy of your LifeOS data.",
        risk="MEDIUM",
        kind="data",
    ),
)


def spec_by_code(code: str) -> PermissionSpec | None:
    for spec in PERMISSION_CATALOG:
        if spec.code == code:
            return spec
    return None
