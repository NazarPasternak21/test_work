from __future__ import annotations

import uuid

from arq.jobs import Job
from sqlalchemy import select

from app.core.db import SessionLocal
from app.crud.crud_addresses import address_crud
from app.models.address import Address


async def validate_address(ctx, address_id: str) -> dict:
    """Background job that simulates ShipEngine-like address validation.

    In a real integration you'd call ShipEngine /v1/addresses/validate.
    Here we implement deterministic validation rules to show:
    - async job execution (ARQ)
    - DB transaction/update
    """
    addr_uuid = uuid.UUID(address_id)

    async with SessionLocal() as session:
        # basic fetch
        res = await session.execute(select(Address).where(Address.id == addr_uuid))
        obj = res.scalar_one_or_none()
        if not obj:
            return {"ok": False, "reason": "Address not found"}

        # Demo validation rules:
        # - country_code must be 2 letters (already enforced)
        # - postal_code must have at least 4 chars
        # - address_line1 must include a number (common street rule)
        has_number = any(ch.isdigit() for ch in obj.address_line1)
        postal_ok = len(obj.postal_code) >= 4

        if has_number and postal_ok:
            await address_crud.mark_validation(session, obj.id, validated=True, status="validated")
            await session.commit()
            return {"ok": True, "status": "validated"}
        else:
            await address_crud.mark_validation(session, obj.id, validated=False, status="unverified")
            await session.commit()
            return {"ok": True, "status": "unverified"}
