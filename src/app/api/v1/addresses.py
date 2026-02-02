from __future__ import annotations

import uuid
from typing import List

from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.ext.asyncio import AsyncSession

from app.api.v1.deps import get_db
from app.crud.crud_addresses import address_crud
from app.schemas.address import AddressCreate, AddressOut, AddressUpdate, JobEnqueued
from app.core.utils.queue import enqueue_validate_address

router = APIRouter()


@router.post("", response_model=AddressOut, status_code=status.HTTP_201_CREATED)
async def create_address(payload: AddressCreate, db: AsyncSession = Depends(get_db)) -> AddressOut:
    obj = await address_crud.create(db, payload)
    return AddressOut.model_validate(obj)


@router.get("/{address_id}", response_model=AddressOut)
async def get_address(address_id: uuid.UUID, db: AsyncSession = Depends(get_db)) -> AddressOut:
    obj = await address_crud.get(db, address_id)
    if not obj:
        raise HTTPException(status_code=404, detail="Address not found")
    return AddressOut.model_validate(obj)


@router.get("", response_model=List[AddressOut])
async def list_addresses(limit: int = 50, offset: int = 0, db: AsyncSession = Depends(get_db)) -> List[AddressOut]:
    items = await address_crud.list(db, limit=limit, offset=offset)
    return [AddressOut.model_validate(x) for x in items]


@router.put("/{address_id}", response_model=AddressOut)
async def update_address(address_id: uuid.UUID, payload: AddressUpdate, db: AsyncSession = Depends(get_db)) -> AddressOut:
    obj = await address_crud.update(db, address_id, payload)
    if not obj:
        raise HTTPException(status_code=404, detail="Address not found")
    return AddressOut.model_validate(obj)


@router.delete("/{address_id}", status_code=status.HTTP_204_NO_CONTENT)
async def delete_address(address_id: uuid.UUID, db: AsyncSession = Depends(get_db)) -> None:
    ok = await address_crud.delete(db, address_id)
    if not ok:
        raise HTTPException(status_code=404, detail="Address not found")


@router.post("/{address_id}/validate", response_model=JobEnqueued, status_code=status.HTTP_202_ACCEPTED)
async def validate_address(address_id: uuid.UUID, db: AsyncSession = Depends(get_db)) -> JobEnqueued:
    # Ensure address exists before enqueuing
    obj = await address_crud.get(db, address_id)
    if not obj:
        raise HTTPException(status_code=404, detail="Address not found")

    job_id = await enqueue_validate_address(address_id)
    return JobEnqueued(job_id=job_id, address_id=address_id)
