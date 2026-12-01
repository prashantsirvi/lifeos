from __future__ import annotations

from collections.abc import Generator

from sqlalchemy import create_engine, event
from sqlalchemy.engine import Engine
from sqlalchemy.orm import Session, sessionmaker
from sqlalchemy.pool import StaticPool

from lifeos.config import Settings


def create_db_engine(url: str, *, is_memory: bool = False) -> Engine:
    connect_args: dict = {"check_same_thread": False, "timeout": 30}
    kwargs: dict = {"future": True}
    if is_memory:
        kwargs["poolclass"] = StaticPool
    engine = create_engine(url, connect_args=connect_args, **kwargs)

    @event.listens_for(engine, "connect")
    def _set_sqlite_pragma(dbapi_connection, _connection_record) -> None:  # type: ignore[no-untyped-def]
        cursor = dbapi_connection.cursor()
        cursor.execute("PRAGMA foreign_keys=ON")
        if not is_memory:
            cursor.execute("PRAGMA journal_mode=WAL")
        cursor.close()

    return engine


def engine_from_settings(settings: Settings) -> Engine:
    settings.resolved_data_dir.mkdir(parents=True, exist_ok=True)
    url = settings.database_url
    is_memory = url.endswith(":memory:") or url == "sqlite://"
    return create_db_engine(url, is_memory=is_memory)


def session_factory(engine: Engine) -> sessionmaker[Session]:
    return sessionmaker(bind=engine, autoflush=False, expire_on_commit=False, future=True)


def iter_sessions(factory: sessionmaker[Session]) -> Generator[Session, None, None]:
    session = factory()
    try:
        yield session
    finally:
        session.close()
