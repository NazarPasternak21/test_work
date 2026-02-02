from __future__ import annotations

from typing import AsyncIterator
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.db.database import db_session


async def get_db() -> AsyncIterator[AsyncSession]:
    async with db_session() as session:
        yield session
