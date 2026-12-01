from __future__ import annotations

import pytest
from fastapi.testclient import TestClient

from lifeos.api.app import create_fastapi_app
from lifeos.config import load_settings
from lifeos.core.app import bootstrap
from lifeos.core.context import LifeOSContext


@pytest.fixture
def context(tmp_path) -> LifeOSContext:
    settings = load_settings(data_dir=tmp_path)
    return bootstrap(settings, use_migrations=False, emit_started=True)


@pytest.fixture
def client(context: LifeOSContext) -> TestClient:
    app = create_fastapi_app(context)
    return TestClient(app)
