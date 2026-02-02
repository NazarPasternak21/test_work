from __future__ import annotations

import uuid
from datetime import datetime
from typing import Literal

from pydantic import BaseModel, ConfigDict, EmailStr, Field

# From ShipEngine OpenAPI:
# address_validation_status: unverified|verified|warning|error
AddressValidationStatus = Literal["unverified", "verified", "warning", "error"]

# address_validation_message_type: error|warning|info
AddressValidationMessageType = Literal["error", "warning", "info"]


class PartialAddress(BaseModel):
    """
    "Strict-ish" address schema (used for CRUD-like resources where we want normal validation).
    Here we keep EmailStr and min_length checks.
    """
    model_config = ConfigDict(extra="forbid")

    name: str | None = Field(default=None, min_length=1)
    phone: str | None = Field(default=None, min_length=1)
    email: EmailStr | None = None
    company_name: str | None = Field(default=None, min_length=1)

    address_line1: str | None = Field(default=None, min_length=1)
    address_line2: str | None = Field(default=None, min_length=1)
    address_line3: str | None = Field(default=None, min_length=1)

    city_locality: str | None = Field(default=None, min_length=1)
    state_province: str | None = Field(default=None, min_length=1)
    postal_code: str | None = Field(default=None, min_length=1)
    country_code: str | None = Field(default=None, min_length=2, max_length=2)

    address_residential_indicator: Literal["unknown", "yes", "no"] | None = "unknown"


class AddressPayload(BaseModel):
    """
    Loose address schema for ShipEngine-like endpoints.

    IMPORTANT:
    - ShipEngine-style POST /addresses/validate accepts an array and returns per-item results,
      even if some items are invalid.
    - Therefore we intentionally accept empty strings/missing fields at request parsing time.
      All validation must happen in business logic (e.g., _simple_validate()).

    Also:
    - email is a plain string here (NOT EmailStr), to allow "" without 422.
      Business logic can treat invalid email as warning/error if you want.
    """
    model_config = ConfigDict(extra="forbid")

    name: str | None = None
    phone: str | None = None
    email: str | None = None
    company_name: str | None = None

    address_line1: str | None = None
    address_line2: str | None = None
    address_line3: str | None = None

    city_locality: str | None = None
    state_province: str | None = None
    postal_code: str | None = None
    country_code: str | None = None

    address_residential_indicator: Literal["unknown", "yes", "no"] | None = "unknown"


class AddressToValidate(AddressPayload):
    """
    Payload model for /addresses/validate items.
    We set defaults to empty strings to avoid request-level validation failures,
    keeping behavior ShipEngine-like (always returns 200 with per-item status).
    """
    address_line1: str = Field(default="")
    city_locality: str = Field(default="")
    state_province: str = Field(default="")
    country_code: str = Field(default="")


class Address(PartialAddress):
    """
    "Strict" address schema (for CRUD entity), aligns with spec expectations.
    """
    name: str = Field(min_length=1)

    address_line1: str = Field(default="", min_length=1)
    city_locality: str = Field(default="", min_length=1)
    state_province: str = Field(default="", min_length=1)
    postal_code: str = Field(default="", min_length=1)


class ResponseMessage(BaseModel):
    model_config = ConfigDict(extra="forbid")

    code: str
    message: str
    type: AddressValidationMessageType
    detail_code: str | None = None


class AddressValidationResult(BaseModel):
    model_config = ConfigDict(extra="forbid")

    status: AddressValidationStatus
    original_address: AddressPayload
    matched_address: AddressPayload | None = None
    messages: list[ResponseMessage] = Field(default_factory=list)


class ValidationStored(AddressValidationResult):
    id: uuid.UUID
    created_at: datetime
