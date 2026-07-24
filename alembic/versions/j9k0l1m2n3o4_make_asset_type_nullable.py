"""make asset_type nullable for liability accounts

Revision ID: j9k0l1m2n3o4
Revises: i8j9k0l1m2n3
Create Date: 2026-07-19

"""
from typing import Sequence, Union

from alembic import op
import sqlalchemy as sa


revision: str = 'j9k0l1m2n3o4'
down_revision: Union[str, Sequence[str], None] = 'i8j9k0l1m2n3'
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


def upgrade() -> None:
    conn = op.get_bind()
    
    # SQLite: recreate table with asset_type nullable
    conn.execute(sa.text("""
        CREATE TABLE accounts_new (
            id VARCHAR NOT NULL,
            name VARCHAR NOT NULL,
            institution VARCHAR,
            country VARCHAR,
            account_type VARCHAR NOT NULL,
            asset_type VARCHAR,
            currency VARCHAR NOT NULL,
            balance FLOAT,
            commodity VARCHAR,
            quantity FLOAT,
            detail TEXT,
            owner VARCHAR,
            is_active BOOLEAN NOT NULL DEFAULT 1,
            created_at VARCHAR NOT NULL,
            updated_at VARCHAR,
            liability_type VARCHAR,
            market_value FLOAT,
            mortgage_amount FLOAT,
            PRIMARY KEY (id)
        )
    """))
    
    conn.execute(sa.text("""
        INSERT INTO accounts_new (
            id, name, institution, country, account_type, asset_type, currency,
            balance, commodity, quantity, detail, owner, is_active, created_at,
            updated_at, liability_type, market_value, mortgage_amount
        )
        SELECT id, name, institution, country, account_type, asset_type, currency,
               balance, commodity, quantity, detail, owner, is_active, created_at,
               updated_at, liability_type, market_value, mortgage_amount
        FROM accounts
    """))
    
    conn.execute(sa.text("DROP TABLE accounts"))
    conn.execute(sa.text("ALTER TABLE accounts_new RENAME TO accounts"))


def downgrade() -> None:
    conn = op.get_bind()
    
    conn.execute(sa.text("""
        CREATE TABLE accounts_new (
            id VARCHAR NOT NULL,
            name VARCHAR NOT NULL,
            institution VARCHAR,
            country VARCHAR,
            account_type VARCHAR NOT NULL,
            asset_type VARCHAR NOT NULL,
            currency VARCHAR NOT NULL,
            balance FLOAT,
            commodity VARCHAR,
            quantity FLOAT,
            detail TEXT,
            owner VARCHAR,
            is_active BOOLEAN NOT NULL DEFAULT 1,
            created_at VARCHAR NOT NULL,
            updated_at VARCHAR,
            liability_type VARCHAR,
            market_value FLOAT,
            mortgage_amount FLOAT,
            PRIMARY KEY (id)
        )
    """))
    
    conn.execute(sa.text("""
        INSERT INTO accounts_new (
            id, name, institution, country, account_type, asset_type, currency,
            balance, commodity, quantity, detail, owner, is_active, created_at,
            updated_at, liability_type, market_value, mortgage_amount
        )
        SELECT id, name, institution, country, account_type,
               COALESCE(asset_type, ''), currency,
               balance, commodity, quantity, detail, owner, is_active, created_at,
               updated_at, liability_type, market_value, mortgage_amount
        FROM accounts
    """))
    
    conn.execute(sa.text("DROP TABLE accounts"))
    conn.execute(sa.text("ALTER TABLE accounts_new RENAME TO accounts"))
