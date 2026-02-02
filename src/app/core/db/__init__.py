"""Database wiring.

Single source of truth for engine/session helpers.

Why: the project previously had *two* engines/sessionmakers (one in
`app.core.db.__init__` and one in `app.core.db.database`). The app runtime
was using `database.py` (via `init_db` and `deps.get_db`), while tests were
overriding the dependency from `__init__.py`, leading to different pools and
event-loop/connection reuse issues.

Export everything from `database.py` so app + tests use the same objects.
"""

from .database import engine, SessionLocal, db_session, get_session, init_db

__all__ = [
    "engine",
    "SessionLocal",
    "db_session",
    "get_session",
    "init_db",
]
