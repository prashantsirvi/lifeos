from __future__ import annotations

from lifeos.config import find_project_root, load_settings


def test_project_root_has_pyproject() -> None:
    root = find_project_root()
    assert (root / "pyproject.toml").exists()


def test_load_settings_creates_data_dir(tmp_path) -> None:
    settings = load_settings(data_dir=tmp_path / "store")
    assert settings.resolved_data_dir.exists()
    assert settings.host == "127.0.0.1"
    assert settings.database_path.name == "lifeos.db"
    assert settings.database_url.startswith("sqlite:///")
