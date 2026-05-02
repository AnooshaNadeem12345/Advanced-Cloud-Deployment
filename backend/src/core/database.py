"""
Database connection setup using SQLModel and SQLAlchemy.

Provides async engine and session factory for database operations.
Configured for Neon Serverless PostgreSQL with tasks schema.

NOTE: Engine creation is lazy to support Vercel serverless cold starts
where environment variables may not be available at import time.
"""

from collections.abc import AsyncGenerator
from contextlib import asynccontextmanager
from typing import Annotated

from fastapi import Depends
from sqlmodel import SQLModel
from sqlalchemy.ext.asyncio import AsyncSession, create_async_engine, async_sessionmaker

from .config import get_settings

# Lazy engine initialization
_engine = None
_async_session_factory = None


def _get_engine():
    """
    Lazily create the async engine on first use.

    This defers database connection setup until the first request,
    ensuring environment variables are available (critical for serverless).
    """
    global _engine, _async_session_factory
    if _engine is None:
        settings = get_settings()
        _engine = create_async_engine(
            url=settings.database_url,
            echo=settings.debug,
            pool_pre_ping=True,
            pool_size=10,
            max_overflow=20,
            connect_args={"ssl": "require"},  # Neon requires SSL
        )
        _async_session_factory = async_sessionmaker(
            bind=_engine,
            class_=AsyncSession,
            expire_on_commit=False,
            autocommit=False,
            autoflush=False,
        )
    return _engine


def _get_session_factory():
    """Get or create the async session factory."""
    _get_engine()  # Ensure engine is created
    return _async_session_factory


async def get_db_session() -> AsyncGenerator[AsyncSession, None]:
    """
    Dependency that provides a database session.

    Yields an async session and ensures proper cleanup after request.
    Use this as a dependency in FastAPI routes.

    Yields:
        AsyncSession: Database session for the request.

    Example:
        @router.get("/tasks")
        async def get_tasks(db: AsyncSession = Depends(get_db_session)):
            # Use db session here
    """
    factory = _get_session_factory()
    session = factory()
    try:
        yield session
        await session.commit()
    except Exception:
        await session.rollback()
        raise
    finally:
        await session.close()


# Type alias for dependency injection
DbSession = Annotated[AsyncSession, Depends(get_db_session)]


async def init_db() -> None:
    """
    Initialize database tables.

    Creates all SQLModel tables in the database.
    Should be called once at application startup.

    Note: In production, use Alembic migrations instead.
    """
    engine = _get_engine()
    async with engine.begin() as conn:
        await conn.run_sync(SQLModel.metadata.create_all)


async def close_db() -> None:
    """
    Close database connections.

    Should be called once at application shutdown.
    No-op in serverless since engine is per-invocation.
    """
    global _engine
    if _engine is not None:
        await _engine.dispose()
        _engine = None
