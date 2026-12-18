"""Async database engine, session factory and FastAPI dependency."""

from collections.abc import AsyncGenerator

from sqlalchemy import text
from sqlalchemy.ext.asyncio import (
    AsyncSession,
    async_sessionmaker,
    create_async_engine,
)

from settings.settings import AppConfig

engine = create_async_engine(
    AppConfig.DATABASE_URL,
    pool_size=5,
    max_overflow=10,
    pool_pre_ping=True,
    pool_recycle=1800,
    echo=False,
)

SessionLocal = async_sessionmaker(
    engine,
    expire_on_commit=False,
    autoflush=False,
)


async def check_database_connection() -> None:
    """Fail fast at startup with a readable message instead of a driver traceback.

    Without this, a stopped Postgres only surfaces on the first request as an
    opaque OSError from deep inside asyncpg.
    """
    try:
        async with engine.connect() as conn:
            await conn.execute(text("SELECT 1"))
    except Exception as exc:
        raise RuntimeError(
            "Cannot reach PostgreSQL.\n"
            f"  DATABASE_URL: {AppConfig.DATABASE_URL}\n"
            "  Check the server is running: systemctl status postgresql\n"
            "  Check the database exists:  psql -l | grep storyvoice"
        ) from exc


async def get_db() -> AsyncGenerator[AsyncSession, None]:
    async with SessionLocal() as session:
        yield session
