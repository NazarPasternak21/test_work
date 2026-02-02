"""create shipengine address validations

Revision ID: 0002
Revises: 0001
Create Date: 2026-02-02

"""

from alembic import op
import sqlalchemy as sa
from sqlalchemy.dialects import postgresql


revision = "0002"
down_revision = "0001"
branch_labels = None
depends_on = None


def upgrade() -> None:
    op.create_table(
        "shipengine_address_validations",
        sa.Column("id", sa.UUID(), primary_key=True),
        sa.Column("status", sa.String(length=20), nullable=False),
        sa.Column("original_address", postgresql.JSONB(astext_type=sa.Text()), nullable=False),
        sa.Column("matched_address", postgresql.JSONB(astext_type=sa.Text()), nullable=True),
        sa.Column("messages", postgresql.JSONB(astext_type=sa.Text()), nullable=False, server_default=sa.text("'[]'::jsonb")),
        sa.Column("created_at", sa.DateTime(timezone=True), server_default=sa.text("now()"), nullable=False),
    )


def downgrade() -> None:
    op.drop_table("shipengine_address_validations")
