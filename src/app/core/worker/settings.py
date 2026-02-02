from __future__ import annotations

from arq.connections import RedisSettings

from app.core.config import settings
from app.core.worker.functions import validate_address


class WorkerSettings:
    redis_settings = RedisSettings(
        host=settings.redis_queue_host,
        port=settings.redis_queue_port,
        database=settings.redis_queue_db,
    )
    functions = [validate_address]
    job_timeout = 30
