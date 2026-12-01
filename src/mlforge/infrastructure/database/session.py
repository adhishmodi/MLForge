"""Async SQLAlchemy engine and session lifecycle."""

from collections.abc import AsyncIterator

from sqlalchemy.ext.asyncio import AsyncSession, async_sessionmaker, create_async_engine

from mlforge.config import get_settings


def create_session_factory() -> async_sessionmaker[AsyncSession] | None:
    """Create a session factory when a database URL is configured."""
    database_url = get_settings().database_url
    if not database_url:
        return None
    engine = create_async_engine(database_url, pool_pre_ping=True, pool_size=5, max_overflow=2)
    return async_sessionmaker(engine, expire_on_commit=False)


async def dispose_engine(factory: async_sessionmaker[AsyncSession] | None) -> None:
    """Dispose the engine associated with a session factory."""
    if factory is not None:
        engine = factory.kw.get("bind")
        if engine is not None:
            await engine.dispose()


async def get_session(factory: async_sessionmaker[AsyncSession]) -> AsyncIterator[AsyncSession]:
    """Yield one transaction-scoped async session."""
    async with factory() as session:
        yield session
