"""add liability_type, market_value, mortgage_amount to accounts

Revision ID: h7i8j9k0l1m2
Revises: f1a2b3c4d5e6
Create Date: 2026-07-19

"""
from typing import Sequence, Union

from alembic import op
import sqlalchemy as sa


revision: str = 'h7i8j9k0l1m2'
down_revision: Union[str, Sequence[str], None] = 'g2h3i4j5k6l7'
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


def upgrade() -> None:
    op.add_column('accounts', sa.Column('liability_type', sa.String(), nullable=True))
    op.add_column('accounts', sa.Column('market_value', sa.Float(), nullable=True))
    op.add_column('accounts', sa.Column('mortgage_amount', sa.Float(), nullable=True))


def downgrade() -> None:
    op.drop_column('accounts', 'mortgage_amount')
    op.drop_column('accounts', 'market_value')
    op.drop_column('accounts', 'liability_type')
