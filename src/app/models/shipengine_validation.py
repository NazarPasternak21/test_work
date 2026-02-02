from __future__ import annotations

import uuid
from datetime import datetime

from sqlalchemy import DateTime, String, func
from sqlalchemy.dialects.postgresql import JSONB, UUID
from sqlalchemy.orm import Mapped, mapped_column

from app.core.db.base import Base


class ShipEngineAddressValidation(Base):
    """Stores results of a ShipEngine-like address validation call."""

    __tablename__ = "shipengine_address_validations"

    id: Mapped[uuid.UUID] = mapped_column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)

    status: Mapped[str] = mapped_column(String(20), nullable=False)  # unverified|verified|warning|error
    original_address: Mapped[dict] = mapped_column(JSONB, nullable=False)
    matched_address: Mapped[dict | None] = mapped_column(JSONB, nullable=True)
    messages: Mapped[list] = mapped_column(JSONB, nullable=False, default=list)

    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), server_default=func.now(), nullable=False)
