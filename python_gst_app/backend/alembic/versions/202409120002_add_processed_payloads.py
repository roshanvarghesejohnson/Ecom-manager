"""add processed payload table"""
from __future__ import annotations

from alembic import op
import sqlalchemy as sa

revision = "202409120002"
down_revision = "202409120001"
branch_labels = None
depends_on = None


def upgrade() -> None:
    op.create_table(
        "processed_payloads",
        sa.Column("id", sa.Integer(), primary_key=True),
        sa.Column("upload_id", sa.Integer(), sa.ForeignKey("uploads.id", ondelete="CASCADE"), nullable=False),
        sa.Column("file_id", sa.String(length=64), nullable=False, unique=True),
        sa.Column("payload_json", sa.JSON(), nullable=False),
        sa.Column("normalized_json", sa.JSON(), nullable=False),
        sa.Column("raw_json", sa.JSON(), nullable=False),
        sa.Column("created_at", sa.DateTime(), nullable=False),
    )


def downgrade() -> None:
    op.drop_table("processed_payloads")
