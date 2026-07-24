"""add sync_history table

Revision ID: 174f403645ee
Revises: r6s7t8u9v0w1
Create Date: 2026-07-21 02:05:26.925139

"""
from typing import Sequence, Union

from alembic import op
import sqlalchemy as sa


# revision identifiers, used by Alembic.
revision: str = '174f403645ee'
down_revision: Union[str, Sequence[str], None] = 'r6s7t8u9v0w1'
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


def upgrade() -> None:
    """Upgrade schema."""
    op.create_table('sync_history',
    sa.Column('id', sa.String(), nullable=False),
    sa.Column('synchronizer_id', sa.String(), nullable=False),
    sa.Column('synced_at', sa.String(), nullable=False),
    sa.Column('account_id', sa.String(), nullable=True),
    sa.Column('account_name', sa.String(), nullable=True),
    sa.Column('positions_count', sa.Integer(), nullable=True),
    sa.Column('created_count', sa.Integer(), nullable=True),
    sa.Column('updated_count', sa.Integer(), nullable=True),
    sa.Column('deleted_count', sa.Integer(), nullable=True),
    sa.Column('positions_summary', sa.Text(), nullable=True),
    sa.ForeignKeyConstraint(['synchronizer_id'], ['synchronizer_config.id']),
    sa.PrimaryKeyConstraint('id')
    )


def downgrade() -> None:
    """Downgrade schema."""
    op.drop_table('sync_history')
