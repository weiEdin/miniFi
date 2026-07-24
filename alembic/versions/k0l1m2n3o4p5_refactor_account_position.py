"""refactor account and position tables

Revision ID: k0l1m2n3o4p5
Revises: j9k0l1m2n3o4
Create Date: 2026-07-19

"""
from typing import Sequence, Union

from alembic import op
import sqlalchemy as sa


revision: str = 'k0l1m2n3o4p5'
down_revision: Union[str, Sequence[str], None] = 'j9k0l1m2n3o4'
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


def upgrade() -> None:
    conn = op.get_bind()

    # 1. Recreate accounts table without financial fields
    conn.execute(sa.text("""
        CREATE TABLE accounts_new (
            id VARCHAR NOT NULL,
            name VARCHAR NOT NULL,
            institution VARCHAR,
            country VARCHAR,
            account_type VARCHAR NOT NULL,
            currency VARCHAR NOT NULL DEFAULT 'GBP',
            detail TEXT,
            owner VARCHAR DEFAULT 'wei',
            is_active BOOLEAN NOT NULL DEFAULT 1,
            created_at VARCHAR NOT NULL,
            updated_at VARCHAR,
            PRIMARY KEY (id)
        )
    """))

    conn.execute(sa.text("""
        INSERT INTO accounts_new (
            id, name, institution, country, account_type, currency,
            detail, owner, is_active, created_at, updated_at
        )
        SELECT id, name, institution, country, account_type, currency,
               detail, owner, is_active, created_at, updated_at
        FROM accounts
    """))

    conn.execute(sa.text("DROP TABLE accounts"))
    conn.execute(sa.text("ALTER TABLE accounts_new RENAME TO accounts"))

    # 2. Create positions table
    conn.execute(sa.text("""
        CREATE TABLE positions (
            id VARCHAR NOT NULL,
            account_id VARCHAR NOT NULL,
            name VARCHAR NOT NULL,
            type VARCHAR NOT NULL,
            asset_type VARCHAR,
            liability_type VARCHAR,
            value FLOAT DEFAULT 0,
            currency VARCHAR NOT NULL DEFAULT 'GBP',
            created_at VARCHAR NOT NULL,
            updated_at VARCHAR,
            PRIMARY KEY (id),
            FOREIGN KEY (account_id) REFERENCES accounts(id) ON DELETE CASCADE
        )
    """))

    # 3. Create position_history table
    conn.execute(sa.text("""
        CREATE TABLE position_history (
            id VARCHAR NOT NULL,
            position_id VARCHAR NOT NULL,
            value FLOAT NOT NULL,
            date VARCHAR NOT NULL,
            created_at VARCHAR,
            PRIMARY KEY (id),
            FOREIGN KEY (position_id) REFERENCES positions(id) ON DELETE CASCADE,
            UNIQUE (position_id, date)
        )
    """))

    # 4. Drop account_balance_history table
    conn.execute(sa.text("DROP TABLE IF EXISTS account_balance_history"))


def downgrade() -> None:
    conn = op.get_bind()

    # Recreate accounts with all old columns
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
            liability_type VARCHAR,
            market_value FLOAT,
            mortgage_amount FLOAT,
            commodity VARCHAR,
            quantity FLOAT,
            detail TEXT,
            owner VARCHAR,
            is_active BOOLEAN NOT NULL DEFAULT 1,
            created_at VARCHAR NOT NULL,
            updated_at VARCHAR,
            PRIMARY KEY (id)
        )
    """))

    conn.execute(sa.text("""
        INSERT INTO accounts_new (
            id, name, institution, country, account_type, currency,
            detail, owner, is_active, created_at, updated_at
        )
        SELECT id, name, institution, country, account_type, currency,
               detail, owner, is_active, created_at, updated_at
        FROM accounts
    """))

    conn.execute(sa.text("DROP TABLE accounts"))
    conn.execute(sa.text("ALTER TABLE accounts_new RENAME TO accounts"))

    conn.execute(sa.text("DROP TABLE IF EXISTS position_history"))
    conn.execute(sa.text("DROP TABLE IF EXISTS positions"))

    conn.execute(sa.text("""
        CREATE TABLE account_balance_history (
            id VARCHAR NOT NULL,
            account_id VARCHAR NOT NULL,
            balance FLOAT NOT NULL,
            date VARCHAR NOT NULL,
            created_at VARCHAR,
            PRIMARY KEY (id),
            FOREIGN KEY (account_id) REFERENCES accounts(id) ON DELETE CASCADE
        )
    """))
