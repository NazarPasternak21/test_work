from __future__ import annotations

from contextlib import asynccontextmanager
from typing import AsyncIterator

from sqlalchemy.ext.asyncio import AsyncSession, async_sessionmaker, create_async_engine
from sqlalchemy.pool import NullPool
from sqlalchemy import text

from app.core.config import settings

engine = create_async_engine(
    settings.database_url_async,
    pool_pre_ping=True,
    # Avoid reusing asyncpg connections across different event loops during tests.
    # This is safe for production too (you can remove it later if you want pooling).
    poolclass=NullPool,
)

# Keep a single sessionmaker name used across the project.
SessionLocal = async_sessionmaker(engine, expire_on_commit=False, class_=AsyncSession)


async def init_db() -> None:
    # Simple connectivity check; schema changes should be done via Alembic.
    async with engine.begin() as conn:
        await conn.execute(text("SELECT 1"))


@asynccontextmanager
async def db_session() -> AsyncIterator[AsyncSession]:
    async with SessionLocal() as session:
        try:
            yield session
            await session.commit()
        except Exception:
            await session.rollback()
            raise


async def get_session() -> AsyncIterator[AsyncSession]:
    async with db_session() as session:
        yield session
