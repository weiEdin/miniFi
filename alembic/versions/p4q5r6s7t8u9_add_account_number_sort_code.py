"""add account_number and sort_code to accounts

Revision ID: p4q5r6s7t8u9
Revises: o3p4q5r6s7t8
Create Date: 2025-07-20

"""
from typing import Sequence, Union

from alembic import op
import sqlalchemy as sa


# revision identifiers, used by Alembic.
revision: str = "p4q5r6s7t8u9"
down_revision: Union[str, None] = "o3p4q5r6s7t8"
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


def upgrade() -> None:
    op.add_column("accounts", sa.Column("account_number", sa.String(), nullable=True))
    op.add_column("accounts", sa.Column("sort_code", sa.String(), nullable=True))


def downgrade() -> None:
    op.drop_column("accounts", "sort_code")
    op.drop_column("accounts", "account_number")
