from __future__ import annotations

import uuid
from typing import List

from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.ext.asyncio import AsyncSession

from app.api.v1.deps import get_db
from app.crud.crud_shipengine_validation import shipengine_validation_crud
from app.schemas.shipengine import (
    Address,
    AddressPayload, AddressToValidate,
    AddressValidationResult,
    ResponseMessage,
    ValidationStored,
)

router = APIRouter()


def _simple_validate(a: AddressToValidate) -> AddressValidationResult:
    """A minimal validator that imitates ShipEngine contract."""
    messages: list[ResponseMessage] = []

    # Always build original as AddressPayload (contract)
    original_payload = AddressPayload(**a.model_dump())

    # ShipEngine contract: even invalid items should return 200 with per-item errors.
    if not (a.address_line1 or "").strip():
        messages.append(
            ResponseMessage(
                code="address_line1_required",
                message="address_line1 is required",
                type="error",
            )
        )
        return AddressValidationResult(
            status="error",
            original_address=original_payload,
            matched_address=None,
            messages=messages,
        )

    # Heuristic: require postal code for US, otherwise allow missing but mark warning/info
    status: AddressValidationStatus = "verified"

    if (a.country_code or "").upper() == "US":
        if not (a.postal_code or "").strip():
            status = "warning"
            messages.append(
                ResponseMessage(
                    code="a1000",
                    message="Postal code is missing; verification may be partial.",
                    type="warning",
                    detail_code="minimum_postal_code_verification_failed",
                )
            )
    else:
        # Non-US with missing postal -> unverified (info)
        if not (a.postal_code or "").strip():
            status = "unverified"
            messages.append(
                ResponseMessage(
                    code="a1001",
                    message="Postal code is missing; address is unverified.",
                    type="info",
                    detail_code="partially_verified_to_city_level",
                )
            )

    # Build matched as AddressPayload too (contract).
    # "Cleaning" mimic: uppercase state/country, keep other fields as-is.
    matched_payload = AddressPayload(
        name=a.name,
        phone=a.phone,
        email=a.email,
        company_name=a.company_name,
        address_line1=a.address_line1,
        address_line2=a.address_line2,
        address_line3=a.address_line3,
        city_locality=a.city_locality,
        state_province=(a.state_province or "").upper() if a.state_province else a.state_province,
        postal_code=a.postal_code,
        country_code=(a.country_code or "").upper() if a.country_code else a.country_code,
        address_residential_indicator=a.address_residential_indicator or "unknown",
    )

    return AddressValidationResult(
        status=status,
        original_address=original_payload,
        matched_address=matched_payload,
        messages=messages,
    )



@router.post(
    "/addresses/validate",
    response_model=List[AddressValidationResult],
    summary="Validate an address (ShipEngine-like contract)",
)
async def shipengine_validate_addresses(
    payload: List[AddressToValidate],
    db: AsyncSession = Depends(get_db),
) -> List[AddressValidationResult]:
    results = [_simple_validate(a) for a in payload]

    rows = []
    for r in results:
        rows.append(
            {
                "status": r.status,
                "original_address": r.original_address.model_dump(),
                "matched_address": r.matched_address.model_dump() if r.matched_address else None,
                "messages": [m.model_dump() for m in r.messages],
            }
        )

    await shipengine_validation_crud.create_many(db, rows)
    # Commit handled by request-level db dependency
    return results



@router.get(
    "/address-validations",
    response_model=list[ValidationStored],
    summary="List stored validation results",
)
async def list_validations(
    limit: int = 50,
    offset: int = 0,
    db: AsyncSession = Depends(get_db),
) -> list[ValidationStored]:
    items = await shipengine_validation_crud.list(db, limit=limit, offset=offset)
    out: list[ValidationStored] = []
    for obj in items:
        out.append(
            ValidationStored(
                id=obj.id,
                status=obj.status,
                original_address=AddressPayload(**obj.original_address),
                matched_address=AddressPayload(**obj.matched_address) if obj.matched_address else None,
                messages=[ResponseMessage(**m) for m in (obj.messages or [])],
                created_at=obj.created_at,
            )
        )
    return out


@router.get(
    "/address-validations/{validation_id}",
    response_model=ValidationStored,
    summary="Read stored validation result",
)
async def get_validation(
    validation_id: uuid.UUID,
    db: AsyncSession = Depends(get_db),
) -> ValidationStored:
    obj = await shipengine_validation_crud.get(db, validation_id)
    if not obj:
        raise HTTPException(status_code=404, detail="Validation not found")

    return ValidationStored(
        id=obj.id,
        status=obj.status,
        original_address=AddressPayload(**obj.original_address),
        matched_address=AddressPayload(**obj.matched_address) if obj.matched_address else None,
        messages=[ResponseMessage(**m) for m in (obj.messages or [])],
        created_at=obj.created_at,
    )
