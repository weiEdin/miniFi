"""add memo to positions

Revision ID: m1n2o3p4q5r6
Revises: k0l1m2n3o4p5
Create Date: 2026-07-19

"""
from typing import Sequence, Union

from alembic import op
import sqlalchemy as sa


revision: str = 'm1n2o3p4q5r6'
down_revision: Union[str, Sequence[str], None] = 'k0l1m2n3o4p5'
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


def upgrade() -> None:
    op.add_column('positions', sa.Column('memo', sa.Text(), nullable=True, server_default=''))


def downgrade() -> None:
    op.drop_column('positions', 'memo')
