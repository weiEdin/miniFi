"""add account_name to synchronizer_config

Revision ID: 3d9783e23043
Revises: 174f403645ee
Create Date: 2026-07-21 02:20:01.428778

"""
from typing import Sequence, Union

from alembic import op
import sqlalchemy as sa


# revision identifiers, used by Alembic.
revision: str = '3d9783e23043'
down_revision: Union[str, Sequence[str], None] = '174f403645ee'
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


def upgrade() -> None:
    """Upgrade schema."""
    op.add_column('synchronizer_config', sa.Column('account_name', sa.String(), nullable=True))


def downgrade() -> None:
    """Downgrade schema."""
    op.drop_column('synchronizer_config', 'account_name')
