from __future__ import annotations

from pathlib import Path

from pydantic_settings import BaseSettings, SettingsConfigDict


def find_project_root() -> Path:
    """Walk upward from this file (and cwd) until pyproject.toml is found."""
    candidates = [Path(__file__).resolve(), *Path(__file__).resolve().parents, Path.cwd()]
    for path in candidates:
        if (path / "pyproject.toml").exists():
            return path
    return Path.cwd()


class Settings(BaseSettings):
    """Runtime configuration. Values come from environment variables or .env."""

    model_config = SettingsConfigDict(
        env_prefix="LIFEOS_",
        env_file=".env",
        env_file_encoding="utf-8",
        extra="ignore",
    )

    host: str = "127.0.0.1"
    port: int = 8765
    log_level: str = "INFO"
    data_dir: Path | None = None
    app_name: str = "LifeOS"

    @property
    def project_root(self) -> Path:
        return find_project_root()

    @property
    def resolved_data_dir(self) -> Path:
        if self.data_dir is not None:
            return Path(self.data_dir)
        return self.project_root / "data"

    @property
    def database_path(self) -> Path:
        return self.resolved_data_dir / "lifeos.db"

    @property
    def database_url(self) -> str:
        # Four slashes: sqlite + absolute Windows path.
        return "sqlite:///" + self.database_path.resolve().as_posix()

    @property
    def log_path(self) -> Path:
        return self.resolved_data_dir / "lifeos.log"


def load_settings(**overrides: object) -> Settings:
    settings = Settings(**overrides)
    settings.resolved_data_dir.mkdir(parents=True, exist_ok=True)
    return settings
