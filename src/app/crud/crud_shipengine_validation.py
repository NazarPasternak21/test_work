from __future__ import annotations

import uuid
from typing import Any

from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.models.shipengine_validation import ShipEngineAddressValidation


class ShipEngineValidationCRUD:
    async def create_many(self, db: AsyncSession, rows: list[dict[str, Any]]) -> list[ShipEngineAddressValidation]:
        objs = [ShipEngineAddressValidation(**row) for row in rows]
        db.add_all(objs)
        await db.flush()  # assign ids
        return objs

    async def get(self, db: AsyncSession, validation_id: uuid.UUID) -> ShipEngineAddressValidation | None:
        res = await db.execute(select(ShipEngineAddressValidation).where(ShipEngineAddressValidation.id == validation_id))
        return res.scalar_one_or_none()

    async def list(self, db: AsyncSession, limit: int = 50, offset: int = 0) -> list[ShipEngineAddressValidation]:
        res = await db.execute(
            select(ShipEngineAddressValidation)
            .order_by(ShipEngineAddressValidation.created_at.desc())
            .limit(limit)
            .offset(offset)
        )
        return list(res.scalars().all())


shipengine_validation_crud = ShipEngineValidationCRUD()
