from __future__ import annotations

import uuid
from datetime import datetime
from typing import Literal

from pydantic import BaseModel, EmailStr, Field


ResidentialIndicator = Literal["unknown", "yes", "no"]


class AddressBase(BaseModel):
    name: str | None = Field(default=None, max_length=255)
    phone: str | None = Field(default=None, max_length=50)
    email: EmailStr | None = None
    company_name: str | None = Field(default=None, max_length=255)

    address_line1: str = Field(min_length=1, max_length=255)
    address_line2: str | None = Field(default=None, max_length=255)
    address_line3: str | None = Field(default=None, max_length=255)

    city_locality: str = Field(min_length=1, max_length=100)
    state_province: str = Field(min_length=1, max_length=100)
    postal_code: str = Field(min_length=1, max_length=30)
    country_code: str = Field(min_length=2, max_length=2)

    address_residential_indicator: ResidentialIndicator = "unknown"


class AddressCreate(AddressBase):
    pass


class AddressUpdate(BaseModel):
    name: str | None = Field(default=None, max_length=255)
    phone: str | None = Field(default=None, max_length=50)
    email: EmailStr | None = None
    company_name: str | None = Field(default=None, max_length=255)

    address_line1: str | None = Field(default=None, min_length=1, max_length=255)
    address_line2: str | None = Field(default=None, max_length=255)
    address_line3: str | None = Field(default=None, max_length=255)

    city_locality: str | None = Field(default=None, min_length=1, max_length=100)
    state_province: str | None = Field(default=None, min_length=1, max_length=100)
    postal_code: str | None = Field(default=None, min_length=1, max_length=30)
    country_code: str | None = Field(default=None, min_length=2, max_length=2)

    address_residential_indicator: ResidentialIndicator | None = None


class AddressOut(AddressBase):
    id: uuid.UUID
    validated: bool
    validation_status: str | None
    created_at: datetime
    updated_at: datetime

    model_config = {"from_attributes": True}
class ValidateRequest(BaseModel):
    # Mirrors ShipEngine "Validate An Address" which accepts an array. We'll accept single or list at API layer.
    address_id: uuid.UUID


class JobEnqueued(BaseModel):
    job_id: str
    address_id: uuid.UUID
