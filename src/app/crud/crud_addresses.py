from __future__ import annotations

import uuid
from datetime import datetime, timezone
from typing import Sequence

from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.models.address import Address
from app.schemas.address import AddressCreate, AddressUpdate


def utcnow() -> datetime:
    return datetime.now(timezone.utc)


class AddressCRUD:
    async def create(self, session: AsyncSession, data: AddressCreate) -> Address:
        obj = Address(**data.model_dump())
        session.add(obj)
        # NOTE: no commit here; transaction is managed by the request-level db dependency.
        await session.flush()
        await session.refresh(obj)  # ensure defaults (created_at/updated_at) are loaded
        return obj

    async def get(self, session: AsyncSession, address_id: uuid.UUID) -> Address | None:
        res = await session.execute(select(Address).where(Address.id == address_id))
        return res.scalar_one_or_none()

    async def list(self, session: AsyncSession, *, limit: int = 50, offset: int = 0) -> Sequence[Address]:
        res = await session.execute(
            select(Address)
            .limit(limit)
            .offset(offset)
            .order_by(Address.created_at.desc())
        )
        return res.scalars().all()

    async def update(self, session: AsyncSession, address_id: uuid.UUID, data: AddressUpdate) -> Address | None:
        obj = await self.get(session, address_id)
        if not obj:
            return None

        payload = data.model_dump(exclude_unset=True)
        for k, v in payload.items():
            setattr(obj, k, v)

        # КЛЮЧОВЕ: updated_at оновлюємо вручну, бо Postgres не робить це сам
        obj.updated_at = utcnow()
        await session.flush()
        await session.refresh(obj)  # return актуальний updated_at
        return obj

    async def delete(self, session: AsyncSession, address_id: uuid.UUID) -> bool:
        obj = await self.get(session, address_id)
        if not obj:
            return False
        await session.delete(obj)
        await session.flush()
        return True

    async def mark_validation(
        self,
        session: AsyncSession,
        address_id: uuid.UUID,
        *,
        validated: bool,
        status: str | None,
    ) -> Address | None:
        obj = await self.get(session, address_id)
        if not obj:
            return None

        obj.validated = validated
        obj.validation_status = status
        obj.updated_at = utcnow()
        await session.flush()
        await session.refresh(obj)
        return obj


address_crud = AddressCRUD()
