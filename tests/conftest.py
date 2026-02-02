import asyncio

import pytest
from asgi_lifespan import LifespanManager
from httpx import ASGITransport, AsyncClient
from sqlalchemy import text

from app.main import create_app
from app.api.v1.deps import get_db
from app.core.db import SessionLocal, engine


@pytest.fixture(scope="session")
def event_loop():
    """Use a single event loop for the whole test session.

    This prevents asyncpg/SQLAlchemy connections from being created in one
    asyncio loop and (accidentally) being awaited/closed in another.
    """
    loop = asyncio.get_event_loop_policy().new_event_loop()
    yield loop
    loop.close()


@pytest.fixture(autouse=True)
async def _clean_db():
    """Clean DB between tests."""
    async with engine.begin() as conn:
        # If you add new tables, add them here too.
        await conn.execute(
            text("TRUNCATE TABLE shipengine_address_validations RESTART IDENTITY CASCADE;")
        )
        await conn.execute(text("TRUNCATE TABLE addresses RESTART IDENTITY CASCADE;"))
    yield


@pytest.fixture
async def client():
    app = create_app()

    # IMPORTANT:
    # The actual routes depend on `get_db` from `app.api.v1.deps`, which uses
    # `db_session` from `app.core.db.database`. We override *get_db* so the app
    # uses our SessionLocal tied to the same engine.
    async def _override_get_db():
        async with SessionLocal() as session:
            try:
                yield session
                # Match production behavior: commit at the end of the request.
                await session.commit()
            except Exception:
                await session.rollback()
                raise

    app.dependency_overrides[get_db] = _override_get_db

    transport = ASGITransport(app=app)

    # Ensure FastAPI startup/shutdown events run in the same loop.
    async with LifespanManager(app):
        async with AsyncClient(transport=transport, base_url="http://test") as ac:
            yield ac

    app.dependency_overrides.clear()
