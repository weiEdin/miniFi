"""Add reference_code cache to synchronizer_config

Revision ID: r6s7t8u9v0w1
Revises: q5r6s7t8u9v0
Create Date: 2026-07-21
"""

from alembic import op
import sqlalchemy as sa


revision = "r6s7t8u9v0w1"
down_revision = "q5r6s7t8u9v0"
branch_labels = None
depends_on = None


def upgrade() -> None:
    op.add_column("synchronizer_config", sa.Column("cached_reference_code", sa.String(), nullable=True))
    op.add_column("synchronizer_config", sa.Column("cached_reference_code_expires_at", sa.String(), nullable=True))


def downgrade() -> None:
    op.drop_column("synchronizer_config", "cached_reference_code_expires_at")
    op.drop_column("synchronizer_config", "cached_reference_code")
