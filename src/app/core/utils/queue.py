from __future__ import annotations

from arq import create_pool
from arq.connections import RedisSettings

from app.core.config import settings


def redis_settings() -> RedisSettings:
    return RedisSettings(
        host=settings.redis_queue_host,
        port=settings.redis_queue_port,
        database=settings.redis_queue_db,
    )


async def enqueue(job_name: str, *args, **kwargs) -> str:
    pool = await create_pool(redis_settings())
    try:
        job = await pool.enqueue_job(job_name, *args, **kwargs)
        if job is None:
            raise RuntimeError("Failed to enqueue job")
        return job.job_id
    finally:
        await pool.close()


async def enqueue_validate_address(address_id) -> str:
    # Job name is registered in worker settings as "validate_address"
    return await enqueue("validate_address", str(address_id))
