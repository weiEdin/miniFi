# Account & Position Refactoring Implementation Plan

> **For agentic workers:** REQUIRED SUB-SKILL: Use superpowers:subagent-driven-development (recommended) or superpowers:executing-plans to implement this plan task-by-task. Steps use checkbox (`- [ ]`) syntax for tracking.

**Goal:** Refactor Account to be a pure container model and introduce Position + PositionHistory models to hold actual financial holdings and their value history.

**Architecture:** Account becomes a lightweight container (name, institution, type, currency). Position is a new child model linked to Account, holding asset/liability details and current value. PositionHistory stores daily value snapshots. Frontend reworked to show positions within accounts.

**Tech Stack:** FastAPI, SQLAlchemy 2.0, Alembic, React 19, TypeScript, TanStack React Query, Tailwind CSS v4, Recharts

## Global Constraints

- SQLite database (file: `data/miniFi.db`)
- SQLAlchemy `DeclarativeBase` with `Base` class
- Alembic migrations with chain revision IDs
- UUID pattern: `acc_`, `pos_`, `posh_` prefixes with `uuid4().hex[:12]`
- Frontend uses custom shadcn/ui-inspired components (Button, Card, Dialog, Input, Select, Tabs, Skeleton, Label)
- React Query for server state, no Redux/Zustand
- API client in `web/src/lib/api.ts` with `fetchApi` helper

---

## Task 1: Database Migration — Slim Accounts, Create Positions Tables

**Files:**
- Create: `alembic/versions/k0l1m2n3o4p5_refactor_account_position.py`
- Modify: `src/core/models.py`

**Interfaces:**
- Consumes: existing `accounts` table with all current columns
- Produces: slimmed `accounts` table, new `positions` table, new `position_history` table, dropped `account_balance_history` table

- [ ] **Step 1: Create the Alembic migration file**

```python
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
```

- [ ] **Step 2: Update `src/core/models.py`**

Replace the entire file with:

```python
from datetime import datetime

from sqlalchemy import Boolean, Column, Float, ForeignKey, String, Text, UniqueConstraint
from sqlalchemy.orm import DeclarativeBase, relationship


class Base(DeclarativeBase):
    pass


class Account(Base):
    __tablename__ = "accounts"

    id = Column(String, primary_key=True)
    name = Column(String, nullable=False)
    institution = Column(String, default="")
    country = Column(String, default="")
    account_type = Column(String, nullable=False)
    currency = Column(String, nullable=False, default="GBP")
    detail = Column(Text, default="")
    owner = Column(String, default="wei")
    is_active = Column(Boolean, nullable=False, default=True)
    created_at = Column(String, nullable=False, default=lambda: datetime.now().isoformat())
    updated_at = Column(String, nullable=True)

    positions = relationship("Position", back_populates="account", cascade="all, delete-orphan")

    def __repr__(self):
        return f"<Account(id={self.id!r}, name={self.name!r})>"


class Position(Base):
    __tablename__ = "positions"

    id = Column(String, primary_key=True)
    account_id = Column(String, ForeignKey("accounts.id", ondelete="CASCADE"), nullable=False)
    name = Column(String, nullable=False)
    type = Column(String, nullable=False)  # "asset" or "liability"
    asset_type = Column(String, nullable=True)
    liability_type = Column(String, nullable=True)
    value = Column(Float, default=0)
    currency = Column(String, nullable=False, default="GBP")
    created_at = Column(String, nullable=False, default=lambda: datetime.now().isoformat())
    updated_at = Column(String, nullable=True)

    account = relationship("Account", back_populates="positions")
    history = relationship("PositionHistory", back_populates="position", cascade="all, delete-orphan")

    def __repr__(self):
        return f"<Position(id={self.id!r}, name={self.name!r})>"


class PositionHistory(Base):
    __tablename__ = "position_history"
    __table_args__ = (UniqueConstraint("position_id", "date"),)

    id = Column(String, primary_key=True)
    position_id = Column(String, ForeignKey("positions.id", ondelete="CASCADE"), nullable=False)
    value = Column(Float, nullable=False)
    date = Column(String, nullable=False)
    created_at = Column(String, default=lambda: datetime.now().isoformat())

    position = relationship("Position", back_populates="history")

    def __repr__(self):
        return f"<PositionHistory(id={self.id!r}, date={self.date!r})>"


class FxRate(Base):
    __tablename__ = "fx_rates"
    __table_args__ = (UniqueConstraint("date", "from_currency", "to_currency"),)

    id = Column(String, primary_key=True)
    date = Column(String, nullable=False)
    from_currency = Column(String, nullable=False)
    to_currency = Column(String, nullable=False)
    rate = Column(Float, nullable=False)

    def __repr__(self):
        return f"<FxRate(from={self.from_currency!r}, to={self.to_currency!r}, rate={self.rate})>"


class Document(Base):
    __tablename__ = "documents"

    id = Column(String, primary_key=True)
    account_id = Column(String, ForeignKey("accounts.id"))
    file_path = Column(String, nullable=False)
    file_type = Column(String, nullable=False)
    statement_period = Column(String)
    import_date = Column(String, nullable=False)
    parser = Column(String, nullable=False)
    confidence = Column(Float)
    review_status = Column(String, default="pending")

    def __repr__(self):
        return f"<Document(id={self.id!r}, file_path={self.file_path!r})>"


class SourceRecord(Base):
    __tablename__ = "source_records"

    id = Column(String, primary_key=True)
    document_id = Column(String, ForeignKey("documents.id"), nullable=False)
    source_type = Column(String, nullable=False)
    raw_json = Column(Text, nullable=False)
    confidence = Column(Float)
    review_status = Column(String, default="pending")

    def __repr__(self):
        return f"<SourceRecord(id={self.id!r}, source_type={self.source_type!r})>"


class ActionLog(Base):
    __tablename__ = "action_log"

    id = Column(String, primary_key=True)
    date = Column(String, nullable=False)
    category = Column(String, nullable=False)
    subcategory = Column(String)
    account_id = Column(String, ForeignKey("accounts.id"))
    amount = Column(Float)
    currency = Column(String)
    description = Column(Text)
    related_asset_ids = Column(Text, default="[]")
    confidence = Column(Float, default=1.0)
    source = Column(String, default="manual")
    status = Column(String, default="pending")

    def __repr__(self):
        return f"<ActionLog(id={self.id!r}, category={self.category!r})>"
```

- [ ] **Step 3: Run migration**

```bash
cd /Users/wei/aiproject/opencode/miniFi
alembic upgrade head
```

Expected: Migration runs successfully, creates `positions` and `position_history` tables, drops `account_balance_history`.

- [ ] **Step 4: Verify tables exist**

```bash
sqlite3 data/miniFi.db ".tables"
```

Expected: `accounts`, `positions`, `position_history`, `fx_rates`, `documents`, `source_records`, `action_log` (no `account_balance_history`).

- [ ] **Step 5: Commit**

```bash
git add alembic/versions/k0l1m2n3o4p5_refactor_account_position.py src/core/models.py
git commit -m "refactor: slim Account model, add Position and PositionHistory models

- Remove financial fields from accounts (asset_type, balance, liability_type,
  market_value, mortgage_amount, commodity, quantity)
- Add positions table with type, asset_type, liability_type, value, currency
- Add position_history table with daily value snapshots
- Drop account_balance_history table
- Fresh start, no data migration"
```

---

## Task 2: Backend — Position Routes (CRUD + History)

**Files:**
- Create: `src/api/routes/positions.py`

**Interfaces:**
- Consumes: `Position`, `PositionHistory` models from `src/core/models.py`, `get_session` from `src/core.db`
- Produces: FastAPI APIRouter with position endpoints

- [ ] **Step 1: Create `src/api/routes/positions.py`**

```python
from datetime import datetime
import uuid

from fastapi import APIRouter, HTTPException

from src.core.db import get_session
from src.core.models import Position, PositionHistory

router = APIRouter()


@router.get("/api/positions")
def get_positions(account_id: str = None):
    with get_session() as session:
        query = session.query(Position)
        if account_id:
            query = query.filter(Position.account_id == account_id)
        positions = query.all()
        return {"positions": [_position_to_dict(p) for p in positions]}


@router.get("/api/positions/{position_id}")
def get_position(position_id: str):
    with get_session() as session:
        position = session.query(Position).filter(Position.id == position_id).first()
        if not position:
            raise HTTPException(status_code=404, detail="Position not found")
        return _position_to_dict(position)


@router.post("/api/positions")
def create_position(data: dict):
    with get_session() as session:
        position_id = data.get("id") or f"pos_{uuid.uuid4().hex[:12]}"
        position = Position(
            id=position_id,
            account_id=data["account_id"],
            name=data["name"],
            type=data["type"],
            asset_type=data.get("asset_type"),
            liability_type=data.get("liability_type"),
            value=data.get("value", 0),
            currency=data.get("currency", "GBP"),
            created_at=datetime.now().isoformat(),
        )
        session.add(position)

        # Auto-create initial history entry for today
        today = datetime.now().strftime("%Y-%m-%d")
        history = PositionHistory(
            id=f"posh_{uuid.uuid4().hex[:12]}",
            position_id=position_id,
            value=position.value,
            date=today,
        )
        session.add(history)

        session.commit()
        return {"status": "created", "position_id": position_id}


@router.put("/api/positions/{position_id}")
def update_position(position_id: str, data: dict):
    with get_session() as session:
        position = session.query(Position).filter(Position.id == position_id).first()
        if not position:
            raise HTTPException(status_code=404, detail="Position not found")

        editable_fields = ["name", "type", "asset_type", "liability_type", "currency"]
        for field in editable_fields:
            if field in data:
                setattr(position, field, data[field])

        # If value changed, auto-log today's history
        if "value" in data and data["value"] != position.value:
            position.value = data["value"]
            today = datetime.now().strftime("%Y-%m-%d")
            existing = (
                session.query(PositionHistory)
                .filter(PositionHistory.position_id == position_id, PositionHistory.date == today)
                .first()
            )
            if existing:
                existing.value = position.value
            else:
                history = PositionHistory(
                    id=f"posh_{uuid.uuid4().hex[:12]}",
                    position_id=position_id,
                    value=position.value,
                    date=today,
                )
                session.add(history)

        position.updated_at = datetime.now().isoformat()
        session.commit()
        return {"status": "updated", "position_id": position_id}


@router.delete("/api/positions/{position_id}")
def delete_position(position_id: str):
    with get_session() as session:
        position = session.query(Position).filter(Position.id == position_id).first()
        if not position:
            raise HTTPException(status_code=404, detail="Position not found")
        session.delete(position)
        session.commit()
        return {"status": "deleted", "position_id": position_id}


@router.get("/api/positions/{position_id}/history")
def get_position_history(position_id: str, days: int = 30):
    with get_session() as session:
        position = session.query(Position).filter(Position.id == position_id).first()
        if not position:
            raise HTTPException(status_code=404, detail="Position not found")
        history = (
            session.query(PositionHistory)
            .filter(PositionHistory.position_id == position_id)
            .order_by(PositionHistory.date.desc())
            .limit(days)
            .all()
        )
        return {"history": [{"value": h.value, "date": h.date} for h in history]}


@router.post("/api/positions/{position_id}/history")
def add_position_history(position_id: str, data: dict):
    with get_session() as session:
        position = session.query(Position).filter(Position.id == position_id).first()
        if not position:
            raise HTTPException(status_code=404, detail="Position not found")

        date_str = data.get("date", "")
        value = data.get("value")

        if not date_str or value is None:
            raise HTTPException(status_code=400, detail="date and value are required")

        try:
            datetime.strptime(date_str, "%Y-%m-%d")
        except ValueError:
            raise HTTPException(status_code=400, detail="date must be in YYYY-MM-DD format")

        existing = (
            session.query(PositionHistory)
            .filter(PositionHistory.position_id == position_id, PositionHistory.date == date_str)
            .first()
        )
        if existing:
            existing.value = value
        else:
            entry = PositionHistory(
                id=f"posh_{uuid.uuid4().hex[:12]}",
                position_id=position_id,
                value=value,
                date=date_str,
            )
            session.add(entry)

        session.commit()
        return {"status": "ok", "date": date_str, "value": value}


@router.delete("/api/positions/{position_id}/history/{date}")
def delete_position_history(position_id: str, date: str):
    with get_session() as session:
        position = session.query(Position).filter(Position.id == position_id).first()
        if not position:
            raise HTTPException(status_code=404, detail="Position not found")

        entry = (
            session.query(PositionHistory)
            .filter(PositionHistory.position_id == position_id, PositionHistory.date == date)
            .first()
        )
        if not entry:
            raise HTTPException(status_code=404, detail="History entry not found")

        session.delete(entry)
        session.commit()
        return {"status": "deleted", "date": date}


def _position_to_dict(position: Position) -> dict:
    return {
        "id": position.id,
        "account_id": position.account_id,
        "name": position.name,
        "type": position.type,
        "asset_type": position.asset_type,
        "liability_type": position.liability_type,
        "value": position.value,
        "currency": position.currency,
        "created_at": position.created_at,
        "updated_at": position.updated_at,
    }
```

- [ ] **Step 2: Register router in `src/api/app.py`**

Add import and include:

```python
from src.api.routes.positions import router as positions_router
```

And add after the accounts_router line:

```python
app.include_router(positions_router)
```

- [ ] **Step 3: Test the API manually**

```bash
cd /Users/wei/aiproject/opencode/miniFi
uvicorn src.api.app:create_app --factory --reload
```

Then in another terminal:
```bash
# Create a test position
curl -X POST http://localhost:8000/api/positions \
  -H "Content-Type: application/json" \
  -d '{"account_id": "test", "name": "Test", "type": "asset", "asset_type": "cash", "value": 1000, "currency": "GBP"}'
```

Expected: Returns `{"status": "created", "position_id": "pos_..."}`

- [ ] **Step 4: Commit**

```bash
git add src/api/routes/positions.py src/api/app.py
git commit -m "feat: add Position CRUD and history API routes"
```

---

## Task 3: Backend — Simplify Account Routes

**Files:**
- Modify: `src/api/routes/accounts.py`

**Interfaces:**
- Consumes: slimmed `Account` model, `Position` model
- Produces: simplified account routes with positions sub-route

- [ ] **Step 1: Rewrite `src/api/routes/accounts.py`**

```python
from datetime import datetime
import uuid

from fastapi import APIRouter, HTTPException

from src.core.db import get_session
from src.core.models import Account, Position

router = APIRouter()


@router.get("/api/accounts")
def get_accounts():
    with get_session() as session:
        accounts = session.query(Account).all()
        return {"accounts": [_account_to_dict(a) for a in accounts]}


@router.get("/api/accounts/{account_id}")
def get_account(account_id: str):
    with get_session() as session:
        account = session.query(Account).filter(Account.id == account_id).first()
        if not account:
            raise HTTPException(status_code=404, detail="Account not found")
        return _account_to_dict(account)


@router.get("/api/accounts/{account_id}/positions")
def get_account_positions(account_id: str):
    with get_session() as session:
        account = session.query(Account).filter(Account.id == account_id).first()
        if not account:
            raise HTTPException(status_code=404, detail="Account not found")
        positions = session.query(Position).filter(Position.account_id == account_id).all()
        return {"positions": [_position_to_dict(p) for p in positions]}


@router.post("/api/accounts")
def create_account(data: dict):
    with get_session() as session:
        account_id = data.get("id") or f"acc_{uuid.uuid4().hex[:12]}"
        account = Account(
            id=account_id,
            name=data["name"],
            institution=data.get("institution", ""),
            country=data.get("country", ""),
            account_type=data["account_type"],
            currency=data.get("currency", "GBP"),
            detail=data.get("detail", ""),
            owner=data.get("owner", "wei"),
            is_active=data.get("is_active", True),
            created_at=datetime.now().isoformat(),
        )
        session.add(account)
        session.commit()
        return {"status": "created", "account_id": account_id}


@router.put("/api/accounts/{account_id}")
def update_account(account_id: str, data: dict):
    with get_session() as session:
        account = session.query(Account).filter(Account.id == account_id).first()
        if not account:
            raise HTTPException(status_code=404, detail="Account not found")
        editable_fields = ["name", "institution", "country", "account_type", "currency", "detail", "owner"]
        for field in editable_fields:
            if field in data:
                setattr(account, field, data[field])
        account.updated_at = datetime.now().isoformat()
        session.commit()
        return {"status": "updated", "account_id": account_id}


@router.put("/api/accounts/{account_id}/deactivate")
def deactivate_account(account_id: str):
    with get_session() as session:
        account = session.query(Account).filter(Account.id == account_id).first()
        if not account:
            raise HTTPException(status_code=404, detail="Account not found")
        account.is_active = False
        account.updated_at = datetime.now().isoformat()
        session.commit()
        return {"status": "deactivated", "account_id": account_id}


@router.put("/api/accounts/{account_id}/activate")
def activate_account(account_id: str):
    with get_session() as session:
        account = session.query(Account).filter(Account.id == account_id).first()
        if not account:
            raise HTTPException(status_code=404, detail="Account not found")
        account.is_active = True
        account.updated_at = datetime.now().isoformat()
        session.commit()
        return {"status": "activated", "account_id": account_id}


@router.delete("/api/accounts/{account_id}")
def delete_account(account_id: str):
    with get_session() as session:
        account = session.query(Account).filter(Account.id == account_id).first()
        if not account:
            raise HTTPException(status_code=404, detail="Account not found")
        session.delete(account)
        session.commit()
        return {"status": "deleted", "account_id": account_id}


def _account_to_dict(account: Account) -> dict:
    return {
        "id": account.id,
        "name": account.name,
        "institution": account.institution,
        "country": account.country,
        "account_type": account.account_type,
        "currency": account.currency,
        "detail": account.detail or "",
        "owner": account.owner,
        "is_active": account.is_active,
        "created_at": account.created_at,
        "updated_at": account.updated_at,
    }


def _position_to_dict(position: Position) -> dict:
    return {
        "id": position.id,
        "account_id": position.account_id,
        "name": position.name,
        "type": position.type,
        "asset_type": position.asset_type,
        "liability_type": position.liability_type,
        "value": position.value,
        "currency": position.currency,
        "created_at": position.created_at,
        "updated_at": position.updated_at,
    }
```

- [ ] **Step 2: Commit**

```bash
git add src/api/routes/accounts.py
git commit -m "refactor: simplify Account routes, remove balance-history endpoints"
```

---

## Task 4: Backend — Rework Dashboard Route

**Files:**
- Modify: `src/api/routes/dashboard.py`

**Interfaces:**
- Consumes: `Account` and `Position` models
- Produces: dashboard API with net worth calculated from positions

- [ ] **Step 1: Rewrite `src/api/routes/dashboard.py`**

```python
from fastapi import APIRouter

from src.core.config import load_settings_config
from src.core.db import get_session
from src.core.models import Account, Position

router = APIRouter()


@router.get("/api/dashboard")
def get_dashboard():
    settings = load_settings_config()

    with get_session() as session:
        accounts = (
            session.query(Account).filter(Account.is_active == True).all()  # noqa: E712
        )
        account_ids = [a.id for a in accounts]

        positions = session.query(Position).filter(Position.account_id.in_(account_ids)).all() if account_ids else []

        net_worth = 0.0
        cash_balance = 0.0
        total_assets = 0.0
        total_liabilities = 0.0

        for p in positions:
            value = p.value or 0.0
            if p.type == "liability":
                net_worth -= abs(value)
                total_liabilities += abs(value)
            else:
                net_worth += value
                total_assets += value

            if p.asset_type == "cash":
                cash_balance += value

        account_count = len(accounts)
        position_count = len(positions)

    return {
        "net_worth": net_worth,
        "net_worth_currency": settings.base_currency,
        "cash_balance": cash_balance,
        "total_assets": total_assets,
        "total_liabilities": total_liabilities,
        "account_count": account_count,
        "position_count": position_count,
        "health_score": 0.0,
        "health_status": "unknown",
    }
```

- [ ] **Step 2: Commit**

```bash
git add src/api/routes/dashboard.py
git commit -m "refactor: dashboard now calculates net worth from positions"
```

---

## Task 5: Frontend — Update TypeScript Types and API Client

**Files:**
- Modify: `web/src/hooks/useAccounts.ts`
- Modify: `web/src/lib/api.ts`
- Create: `web/src/hooks/usePositions.ts`

**Interfaces:**
- Consumes: backend API responses
- Produces: TypeScript interfaces and API functions for Account and Position

- [ ] **Step 1: Update `web/src/hooks/useAccounts.ts`**

```typescript
import { useQuery } from '@tanstack/react-query';
import { api } from '../lib/api';

export interface AccountData {
  id: string;
  name: string;
  institution: string;
  country: string;
  account_type: string;
  currency: string;
  detail: string;
  owner: string;
  is_active: boolean;
  created_at: string;
  updated_at?: string | null;
}

export interface AccountsData {
  accounts: AccountData[];
}

export function useAccounts() {
  return useQuery<AccountsData>({
    queryKey: ['accounts'],
    queryFn: () => api.accounts.list() as Promise<AccountsData>,
  });
}

export { useAccounts as useAssets };
```

- [ ] **Step 2: Create `web/src/hooks/usePositions.ts`**

```typescript
import { useQuery } from '@tanstack/react-query';
import { api } from '../lib/api';

export interface PositionData {
  id: string;
  account_id: string;
  name: string;
  type: string;
  asset_type: string | null;
  liability_type: string | null;
  value: number;
  currency: string;
  created_at: string;
  updated_at?: string | null;
}

export interface PositionsData {
  positions: PositionData[];
}

export interface PositionHistoryEntry {
  value: number;
  date: string;
}

export interface PositionHistoryData {
  history: PositionHistoryEntry[];
}

export function usePositions(accountId?: string) {
  return useQuery<PositionsData>({
    queryKey: ['positions', accountId],
    queryFn: () => api.positions.list(accountId) as Promise<PositionsData>,
  });
}

export function usePosition(id: string) {
  return useQuery<PositionData>({
    queryKey: ['position', id],
    queryFn: () => api.positions.get(id) as Promise<PositionData>,
  });
}

export function usePositionHistory(id: string, days: number = 30) {
  return useQuery<PositionHistoryData>({
    queryKey: ['position-history', id, days],
    queryFn: () => api.positions.history(id, days) as Promise<PositionHistoryData>,
  });
}
```

- [ ] **Step 3: Update `web/src/lib/api.ts`**

```typescript
const API_BASE = '/api';

export async function fetchApi<T>(endpoint: string, options?: RequestInit): Promise<T> {
  const response = await fetch(`${API_BASE}${endpoint}`, {
    ...options,
    headers: {
      'Content-Type': 'application/json',
      ...options?.headers,
    },
  });

  if (!response.ok) {
    throw new Error(`API error: ${response.statusText}`);
  }

  return response.json();
}

export const api = {
  dashboard: {
    get: () => fetchApi('/dashboard'),
  },
  health: {
    get: () => fetchApi('/health'),
  },
  accounts: {
    list: () => fetchApi('/accounts'),
    get: (id: string) => fetchApi(`/accounts/${id}`),
    create: (data: any) => fetchApi('/accounts', { method: 'POST', body: JSON.stringify(data) }),
    update: (id: string, data: any) => fetchApi(`/accounts/${id}`, { method: 'PUT', body: JSON.stringify(data) }),
    deactivate: (id: string) => fetchApi(`/accounts/${id}/deactivate`, { method: 'PUT' }),
    activate: (id: string) => fetchApi(`/accounts/${id}/activate`, { method: 'PUT' }),
    delete: (id: string) => fetchApi(`/accounts/${id}`, { method: 'DELETE' }),
    positions: (id: string) => fetchApi(`/accounts/${id}/positions`),
  },
  positions: {
    list: (accountId?: string) => fetchApi(`/positions${accountId ? `?account_id=${accountId}` : ''}`),
    get: (id: string) => fetchApi(`/positions/${id}`),
    create: (data: any) => fetchApi('/positions', { method: 'POST', body: JSON.stringify(data) }),
    update: (id: string, data: any) => fetchApi(`/positions/${id}`, { method: 'PUT', body: JSON.stringify(data) }),
    delete: (id: string) => fetchApi(`/positions/${id}`, { method: 'DELETE' }),
    history: (id: string, days?: number) => fetchApi(`/positions/${id}/history${days ? `?days=${days}` : ''}`),
    addHistory: (id: string, date: string, value: number) =>
      fetchApi(`/positions/${id}/history`, { method: 'POST', body: JSON.stringify({ date, value }) }),
    deleteHistory: (id: string, date: string) =>
      fetchApi(`/positions/${id}/history/${date}`, { method: 'DELETE' }),
  },
  ruleTypes: {
    list: () => fetchApi('/rule-types'),
    create: (data: any) => fetchApi('/rule-types', { method: 'POST', body: JSON.stringify(data) }),
    update: (id: string, data: any) => fetchApi(`/rule-types/${id}`, { method: 'PUT', body: JSON.stringify(data) }),
    delete: (id: string) => fetchApi(`/rule-types/${id}`, { method: 'DELETE' }),
  },
  ruleInstances: {
    list: (accountId?: string) => fetchApi(`/rule-instances${accountId ? `?account_id=${accountId}` : ''}`),
    create: (data: any) => fetchApi('/rule-instances', { method: 'POST', body: JSON.stringify(data) }),
    update: (id: string, data: any) => fetchApi(`/rule-instances/${id}`, { method: 'PUT', body: JSON.stringify(data) }),
    delete: (id: string) => fetchApi(`/rule-instances/${id}`, { method: 'DELETE' }),
  },
  import: {
    upload: (file: File, accountId: string) => {
      const formData = new FormData();
      formData.append('file', file);
      formData.append('account_id', accountId);
      return fetch(`${API_BASE}/upload`, { method: 'POST', body: formData }).then(r => r.json());
    },
  },
  reports: {
    list: () => fetchApi('/reports'),
  },
  rules: {
    list: () => fetchApi('/rules'),
    update: (id: string, data: any) => fetchApi(`/rules/${id}`, { method: 'PUT', body: JSON.stringify(data) }),
  },
  assetTypes: {
    get: () => fetchApi('/asset-types'),
  },
  liabilityTypes: {
    get: () => fetchApi('/liability-types'),
  },
  accountTypes: {
    get: () => fetchApi('/account-types'),
  },
  commodityTypes: {
    get: () => fetchApi('/commodity-types'),
  },
  settings: {
    get: () => fetchApi('/settings'),
    update: (data: any) => fetchApi('/settings', { method: 'PUT', body: JSON.stringify(data) }),
  },
};
```

- [ ] **Step 4: Commit**

```bash
git add web/src/hooks/useAccounts.ts web/src/hooks/usePositions.ts web/src/lib/api.ts
git commit -m "refactor: update TypeScript types and API client for Position model"
```

---

## Task 6: Frontend — Create PositionDetail Page

**Files:**
- Create: `web/src/pages/PositionDetail.tsx`

**Interfaces:**
- Consumes: `usePosition`, `usePositionHistory` hooks, `api.positions` methods
- Produces: Position detail page with history list

- [ ] **Step 1: Create `web/src/pages/PositionDetail.tsx`**

```tsx
import { useState } from 'react';
import { useParams, useNavigate } from 'react-router-dom';
import { useQueryClient } from '@tanstack/react-query';
import { Plus, Trash2 } from 'lucide-react';
import { usePosition, usePositionHistory } from '../hooks/usePositions';
import { api } from '../lib/api';
import { Button } from '../components/ui/button';
import { Card, CardContent, CardHeader, CardTitle } from '../components/ui/card';
import { Dialog, DialogContent, DialogHeader, DialogTitle } from '../components/ui/dialog';
import { Input } from '../components/ui/input';
import { Skeleton } from '../components/ui/skeleton';

export function PositionDetail() {
  const { id } = useParams<{ id: string }>();
  const navigate = useNavigate();
  const queryClient = useQueryClient();

  const { data: position, isLoading: positionLoading } = usePosition(id!);
  const { data: historyData, isLoading: historyLoading } = usePositionHistory(id!, 30);

  const [addHistoryOpen, setAddHistoryOpen] = useState(false);
  const [historyDate, setHistoryDate] = useState(new Date().toISOString().split('T')[0]);
  const [historyValue, setHistoryValue] = useState('');
  const [deleteConfirmOpen, setDeleteConfirmOpen] = useState(false);
  const [deleteTargetDate, setDeleteTargetDate] = useState('');
  const [deletePositionOpen, setDeletePositionOpen] = useState(false);

  if (positionLoading || historyLoading) {
    return (
      <div className="space-y-6">
        <Skeleton className="h-32" />
        <Skeleton className="h-64" />
      </div>
    );
  }

  const history = historyData?.history || [];

  const handleAddHistory = async () => {
    if (!historyDate || !historyValue) return;
    await api.positions.addHistory(id!, historyDate, parseFloat(historyValue));
    queryClient.invalidateQueries({ queryKey: ['position-history', id] });
    queryClient.invalidateQueries({ queryKey: ['position', id] });
    setAddHistoryOpen(false);
    setHistoryValue('');
  };

  const handleDeleteHistory = async () => {
    await api.positions.deleteHistory(id!, deleteTargetDate);
    queryClient.invalidateQueries({ queryKey: ['position-history', id] });
    queryClient.invalidateQueries({ queryKey: ['position', id] });
    setDeleteConfirmOpen(false);
    setDeleteTargetDate('');
  };

  const handleDeletePosition = async () => {
    await api.positions.delete(id!);
    queryClient.invalidateQueries({ queryKey: ['positions', position?.account_id] });
    queryClient.invalidateQueries({ queryKey: ['accounts'] });
    navigate(`/accounts/${position?.account_id}`);
  };

  const typeLabel = position?.type === 'liability'
    ? (position?.liability_type || 'Liability')
    : (position?.asset_type || 'Asset');

  return (
    <div className="space-y-6">
      <div className="flex items-center gap-4">
        <Button variant="ghost" onClick={() => navigate(`/accounts/${position?.account_id}`)}>
          ← Back
        </Button>
        <h1 className="text-2xl font-bold">{position?.name}</h1>
      </div>

      <Card>
        <CardHeader>
          <CardTitle>Position Info</CardTitle>
        </CardHeader>
        <CardContent>
          <div className="grid grid-cols-2 gap-4">
            <div>
              <p className="text-sm text-muted-foreground">Current Value</p>
              <p className="text-2xl font-bold">
                {new Intl.NumberFormat('en-US', {
                  style: 'currency',
                  currency: position?.currency,
                }).format(position?.value || 0)}
              </p>
            </div>
            <div>
              <p className="text-sm text-muted-foreground">Type</p>
              <span className={`inline-flex items-center px-2 py-0.5 rounded-full text-xs font-medium ${
                position?.type === 'liability'
                  ? 'bg-red-100 text-red-700'
                  : 'bg-green-100 text-green-700'
              }`}>
                {position?.type === 'liability' ? 'Liability' : 'Asset'}
              </span>
            </div>
            <div>
              <p className="text-sm text-muted-foreground">{position?.type === 'liability' ? 'Liability Type' : 'Asset Type'}</p>
              <p>{typeLabel}</p>
            </div>
            <div>
              <p className="text-sm text-muted-foreground">Currency</p>
              <p>{position?.currency}</p>
            </div>
            {position?.updated_at && (
              <div>
                <p className="text-sm text-muted-foreground">Last Updated</p>
                <p>{new Date(position.updated_at).toLocaleDateString()}</p>
              </div>
            )}
          </div>
        </CardContent>
      </Card>

      <Card>
        <CardHeader className="flex flex-row items-center justify-between">
          <CardTitle>Value History (30 days)</CardTitle>
          <Button
            variant="outline"
            size="sm"
            onClick={() => setAddHistoryOpen(true)}
            className="flex items-center gap-1.5"
          >
            <Plus className="h-4 w-4" />
            Add History
          </Button>
        </CardHeader>
        <CardContent>
          {history.length > 0 ? (
            <div className="space-y-2">
              {history.map((entry, index) => (
                <div key={index} className="flex justify-between items-center p-2 border rounded">
                  <span className="text-sm text-muted-foreground">{entry.date}</span>
                  <div className="flex items-center gap-3">
                    <span className="font-medium">
                      {new Intl.NumberFormat('en-US', {
                        style: 'currency',
                        currency: position?.currency,
                      }).format(entry.value)}
                    </span>
                    <button
                      onClick={() => {
                        setDeleteTargetDate(entry.date);
                        setDeleteConfirmOpen(true);
                      }}
                      className="p-1 text-muted-foreground hover:text-red-500 transition-colors"
                      title="Delete entry"
                    >
                      <Trash2 className="h-4 w-4" />
                    </button>
                  </div>
                </div>
              ))}
            </div>
          ) : (
            <p className="text-center text-muted-foreground py-4">No history yet</p>
          )}
        </CardContent>
      </Card>

      <div className="flex gap-2">
        <Button variant="destructive" onClick={() => setDeletePositionOpen(true)}>
          Delete Position
        </Button>
      </div>

      <Dialog open={addHistoryOpen} onOpenChange={setAddHistoryOpen}>
        <DialogContent>
          <DialogHeader>
            <DialogTitle>Add History Entry</DialogTitle>
          </DialogHeader>
          <div className="space-y-4 py-2">
            <div className="space-y-2">
              <label className="text-sm font-medium">Date</label>
              <Input
                type="date"
                value={historyDate}
                max={new Date().toISOString().split('T')[0]}
                onChange={(e) => setHistoryDate(e.target.value)}
              />
            </div>
            <div className="space-y-2">
              <label className="text-sm font-medium">Value</label>
              <Input
                type="number"
                placeholder="0.00"
                value={historyValue}
                onChange={(e) => setHistoryValue(e.target.value)}
              />
            </div>
          </div>
          <div className="flex justify-end gap-2 pt-4">
            <Button variant="outline" onClick={() => setAddHistoryOpen(false)}>Cancel</Button>
            <Button onClick={handleAddHistory} disabled={!historyDate || !historyValue}>Add</Button>
          </div>
        </DialogContent>
      </Dialog>

      <Dialog open={deleteConfirmOpen} onOpenChange={setDeleteConfirmOpen}>
        <DialogContent>
          <DialogHeader>
            <DialogTitle>Delete History Entry</DialogTitle>
          </DialogHeader>
          <p className="text-sm text-muted-foreground">
            Are you sure you want to delete the entry for <span className="font-medium text-foreground">{deleteTargetDate}</span>?
          </p>
          <div className="flex justify-end gap-2 pt-4">
            <Button variant="outline" onClick={() => setDeleteConfirmOpen(false)}>Cancel</Button>
            <Button variant="destructive" onClick={handleDeleteHistory}>Delete</Button>
          </div>
        </DialogContent>
      </Dialog>

      <Dialog open={deletePositionOpen} onOpenChange={setDeletePositionOpen}>
        <DialogContent>
          <DialogHeader>
            <DialogTitle>Delete Position</DialogTitle>
          </DialogHeader>
          <p className="text-sm text-muted-foreground">
            Are you sure you want to delete <span className="font-medium text-foreground">{position?.name}</span>? This will also delete all history entries ({history.length} entries).
          </p>
          <div className="flex justify-end gap-2 pt-4">
            <Button variant="outline" onClick={() => setDeletePositionOpen(false)}>Cancel</Button>
            <Button variant="destructive" onClick={handleDeletePosition}>Delete</Button>
          </div>
        </DialogContent>
      </Dialog>
    </div>
  );
}
```

- [ ] **Step 2: Commit**

```bash
git add web/src/pages/PositionDetail.tsx
git commit -m "feat: add PositionDetail page with history management"
```

---

## Task 7: Frontend — Update AccountDetail Page

**Files:**
- Modify: `web/src/pages/AccountDetail.tsx`
- Delete: `web/src/components/accounts/AddBalanceDialog.tsx` (no longer needed)

**Interfaces:**
- Consumes: `useAccount` hook, `usePositions` hook, `api.accounts` and `api.positions` methods
- Produces: AccountDetail page showing positions grid

- [ ] **Step 1: Rewrite `web/src/pages/AccountDetail.tsx`**

```tsx
import { useState } from 'react';
import { useParams, useNavigate } from 'react-router-dom';
import { useQueryClient } from '@tanstack/react-query';
import { Plus, Trash2 } from 'lucide-react';
import { useAccount } from '../hooks/useAccounts';
import { usePositions } from '../hooks/usePositions';
import type { AccountData } from '../hooks/useAccounts';
import { api } from '../lib/api';
import { Button } from '../components/ui/button';
import { Card, CardContent, CardHeader, CardTitle } from '../components/ui/card';
import { Dialog, DialogContent, DialogHeader, DialogTitle } from '../components/ui/dialog';
import { Input } from '../components/ui/input';
import { Select, SelectContent, SelectItem, SelectTrigger, SelectValue } from '../components/ui/select';
import { Skeleton } from '../components/ui/skeleton';
import { EditAccountDialog } from '../components/assets/EditAccountDialog';

export function AccountDetail() {
  const { id } = useParams<{ id: string }>();
  const navigate = useNavigate();
  const queryClient = useQueryClient();

  const { data: account, isLoading: accountLoading } = useAccount(id!);
  const { data: positionsData, isLoading: positionsLoading } = usePositions(id!);

  const [editAccountDialogOpen, setEditAccountDialogOpen] = useState(false);
  const [detailDialogOpen, setDetailDialogOpen] = useState(false);
  const [addPositionOpen, setAddPositionOpen] = useState(false);
  const [deleteAccountOpen, setDeleteAccountOpen] = useState(false);
  const [deactivateOpen, setDeactivateOpen] = useState(false);

  // Add position form state
  const [posName, setPosName] = useState('');
  const [posType, setPosType] = useState('asset');
  const [posAssetType, setPosAssetType] = useState('cash');
  const [posLiabilityType, setPosLiabilityType] = useState('');
  const [posValue, setPosValue] = useState('');
  const [posCurrency, setPosCurrency] = useState('GBP');

  if (accountLoading || positionsLoading) {
    return (
      <div className="space-y-6">
        <Skeleton className="h-32" />
        <Skeleton className="h-64" />
      </div>
    );
  }

  const positions = positionsData?.positions || [];

  const handleEditAccount = async (accountId: string, data: Partial<AccountData>) => {
    await api.accounts.update(accountId, data);
    queryClient.invalidateQueries({ queryKey: ['account', id] });
    queryClient.invalidateQueries({ queryKey: ['accounts'] });
  };

  const handleDeactivate = async () => {
    await api.accounts.deactivate(account!.id);
    queryClient.invalidateQueries({ queryKey: ['accounts'] });
    setDeactivateOpen(false);
    navigate('/accounts');
  };

  const handleDeleteAccount = async () => {
    await api.accounts.delete(id!);
    queryClient.invalidateQueries({ queryKey: ['accounts'] });
    navigate('/accounts');
  };

  const handleActivate = async () => {
    await api.accounts.activate(id!);
    queryClient.invalidateQueries({ queryKey: ['account', id] });
    queryClient.invalidateQueries({ queryKey: ['accounts'] });
  };

  const handleAddPosition = async () => {
    if (!posName.trim()) return;
    await api.positions.create({
      account_id: id!,
      name: posName,
      type: posType,
      asset_type: posType === 'asset' ? posAssetType : null,
      liability_type: posType === 'liability' ? posLiabilityType : null,
      value: parseFloat(posValue) || 0,
      currency: posCurrency,
    });
    queryClient.invalidateQueries({ queryKey: ['positions', id] });
    queryClient.invalidateQueries({ queryKey: ['accounts'] });
    setAddPositionOpen(false);
    setPosName('');
    setPosValue('');
  };

  return (
    <div className="space-y-6">
      <div className="flex items-center gap-4">
        <Button variant="ghost" onClick={() => navigate('/accounts')}>
          ← Back
        </Button>
        <h1 className="text-2xl font-bold">{account?.name}</h1>
      </div>

      <Card>
        <CardHeader className="flex flex-row items-center justify-between">
          <CardTitle>Account Info</CardTitle>
          {account?.detail && (
            <button
              onClick={() => setDetailDialogOpen(true)}
              className="flex items-center gap-1.5 text-sm text-muted-foreground hover:text-foreground transition-colors"
            >
              Detail
            </button>
          )}
        </CardHeader>
        <CardContent>
          <div className="grid grid-cols-2 gap-4">
            <div>
              <p className="text-sm text-muted-foreground">Account Type</p>
              <p>{account?.account_type}</p>
            </div>
            <div>
              <p className="text-sm text-muted-foreground">Currency</p>
              <p>{account?.currency}</p>
            </div>
            {account?.institution && (
              <div>
                <p className="text-sm text-muted-foreground">Institution</p>
                <p>{account.institution}</p>
              </div>
            )}
            <div>
              <p className="text-sm text-muted-foreground">Status</p>
              <span className={`inline-flex items-center px-2 py-0.5 rounded-full text-xs font-medium ${
                account?.is_active === false
                  ? 'bg-zinc-100 text-zinc-600'
                  : 'bg-green-100 text-green-700'
              }`}>
                {account?.is_active === false ? 'Inactive' : 'Active'}
              </span>
            </div>
          </div>
        </CardContent>
      </Card>

      <Card>
        <CardHeader className="flex flex-row items-center justify-between">
          <CardTitle>Positions ({positions.length})</CardTitle>
          {account?.is_active !== false && (
            <Button
              variant="outline"
              size="sm"
              onClick={() => setAddPositionOpen(true)}
              className="flex items-center gap-1.5"
            >
              <Plus className="h-4 w-4" />
              Add Position
            </Button>
          )}
        </CardHeader>
        <CardContent>
          {positions.length > 0 ? (
            <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-3 gap-4">
              {positions.map((pos) => (
                <Card
                  key={pos.id}
                  className="cursor-pointer hover:shadow-md transition-shadow"
                  onClick={() => navigate(`/positions/${pos.id}`)}
                >
                  <CardHeader className="flex flex-row items-center justify-between space-y-0 pb-2">
                    <CardTitle className="text-sm font-medium">{pos.name}</CardTitle>
                    <span className={`text-xs px-2 py-1 rounded ${
                      pos.type === 'liability' ? 'bg-red-100 text-red-700' : 'bg-green-100 text-green-700'
                    }`}>
                      {pos.type === 'liability' ? 'Liability' : 'Asset'}
                    </span>
                  </CardHeader>
                  <CardContent>
                    <div className="text-2xl font-bold">
                      {new Intl.NumberFormat('en-US', {
                        style: 'currency',
                        currency: pos.currency,
                      }).format(pos.value)}
                    </div>
                    <p className="text-xs text-muted-foreground mt-1">
                      {pos.type === 'liability' ? pos.liability_type : pos.asset_type}
                    </p>
                  </CardContent>
                </Card>
              ))}
            </div>
          ) : (
            <p className="text-center text-muted-foreground py-4">No positions yet. Add one to start tracking.</p>
          )}
        </CardContent>
      </Card>

      <div className="flex gap-2">
        {account?.is_active !== false ? (
          <>
            <Button variant="outline" onClick={() => setEditAccountDialogOpen(true)}>
              Edit Account
            </Button>
            <Button variant="destructive" onClick={() => setDeactivateOpen(true)}>
              Deactivate
            </Button>
          </>
        ) : (
          <>
            <Button variant="outline" onClick={handleActivate}>
              Activate
            </Button>
            <Button variant="destructive" onClick={() => setDeleteAccountOpen(true)}>
              Delete Account
            </Button>
          </>
        )}
      </div>

      <EditAccountDialog
        open={editAccountDialogOpen}
        onOpenChange={setEditAccountDialogOpen}
        account={account || null}
        onSave={handleEditAccount}
      />

      <Dialog open={addPositionOpen} onOpenChange={setAddPositionOpen}>
        <DialogContent>
          <DialogHeader>
            <DialogTitle>Add Position</DialogTitle>
          </DialogHeader>
          <div className="space-y-4 py-2">
            <div className="space-y-2">
              <label className="text-sm font-medium">Name</label>
              <Input
                placeholder="e.g., Main Savings"
                value={posName}
                onChange={(e) => setPosName(e.target.value)}
              />
            </div>
            <div className="space-y-2">
              <label className="text-sm font-medium">Type</label>
              <Select value={posType} onValueChange={setPosType}>
                <SelectTrigger>
                  <SelectValue />
                </SelectTrigger>
                <SelectContent>
                  <SelectItem value="asset">Asset</SelectItem>
                  <SelectItem value="liability">Liability</SelectItem>
                </SelectContent>
              </Select>
            </div>
            {posType === 'asset' && (
              <div className="space-y-2">
                <label className="text-sm font-medium">Asset Type</label>
                <Select value={posAssetType} onValueChange={setPosAssetType}>
                  <SelectTrigger>
                    <SelectValue />
                  </SelectTrigger>
                  <SelectContent>
                    <SelectItem value="cash">Cash</SelectItem>
                    <SelectItem value="equity">Equity</SelectItem>
                    <SelectItem value="fixed_income">Fixed Income</SelectItem>
                    <SelectItem value="real_estate">Real Estate</SelectItem>
                    <SelectItem value="pension">Pension</SelectItem>
                    <SelectItem value="commodity">Commodity</SelectItem>
                    <SelectItem value="alternative">Alternative</SelectItem>
                  </SelectContent>
                </Select>
              </div>
            )}
            {posType === 'liability' && (
              <div className="space-y-2">
                <label className="text-sm font-medium">Liability Type</label>
                <Select value={posLiabilityType} onValueChange={setPosLiabilityType}>
                  <SelectTrigger>
                    <SelectValue placeholder="Select type" />
                  </SelectTrigger>
                  <SelectContent>
                    <SelectItem value="credit_card">Credit Card</SelectItem>
                    <SelectItem value="mortgage">Mortgage</SelectItem>
                    <SelectItem value="loan">Loan</SelectItem>
                  </SelectContent>
                </Select>
              </div>
            )}
            <div className="space-y-2">
              <label className="text-sm font-medium">Value</label>
              <Input
                type="number"
                placeholder="0.00"
                value={posValue}
                onChange={(e) => setPosValue(e.target.value)}
              />
            </div>
            <div className="space-y-2">
              <label className="text-sm font-medium">Currency</label>
              <Select value={posCurrency} onValueChange={setPosCurrency}>
                <SelectTrigger>
                  <SelectValue />
                </SelectTrigger>
                <SelectContent>
                  <SelectItem value="GBP">GBP</SelectItem>
                  <SelectItem value="USD">USD</SelectItem>
                  <SelectItem value="CNY">CNY</SelectItem>
                  <SelectItem value="HKD">HKD</SelectItem>
                  <SelectItem value="SGD">SGD</SelectItem>
                </SelectContent>
              </Select>
            </div>
          </div>
          <div className="flex justify-end gap-2 pt-4">
            <Button variant="outline" onClick={() => setAddPositionOpen(false)}>Cancel</Button>
            <Button onClick={handleAddPosition} disabled={!posName.trim()}>Add</Button>
          </div>
        </DialogContent>
      </Dialog>

      <Dialog open={detailDialogOpen} onOpenChange={setDetailDialogOpen}>
        <DialogContent>
          <DialogHeader>
            <DialogTitle>Account Details</DialogTitle>
          </DialogHeader>
          <div className="py-2">
            <p className="text-sm leading-relaxed text-muted-foreground whitespace-pre-wrap">
              {account?.detail || 'No details provided.'}
            </p>
          </div>
        </DialogContent>
      </Dialog>

      <Dialog open={deleteAccountOpen} onOpenChange={setDeleteAccountOpen}>
        <DialogContent>
          <DialogHeader>
            <DialogTitle>Delete Account</DialogTitle>
          </DialogHeader>
          <div className="space-y-3">
            <p className="text-sm text-muted-foreground">
              Are you sure you want to delete <span className="font-medium text-foreground">{account?.name}</span>?
            </p>
            <div className="rounded-md bg-red-50 p-3 text-sm text-red-700">
              <p className="font-medium">Warning: This will permanently delete:</p>
              <ul className="mt-1 list-disc list-inside">
                <li>Account information</li>
                <li>All positions ({positions.length} positions)</li>
              </ul>
            </div>
          </div>
          <div className="flex justify-end gap-2 pt-4">
            <Button variant="outline" onClick={() => setDeleteAccountOpen(false)}>Cancel</Button>
            <Button variant="destructive" onClick={handleDeleteAccount}>Delete Account</Button>
          </div>
        </DialogContent>
      </Dialog>

      <Dialog open={deactivateOpen} onOpenChange={setDeactivateOpen}>
        <DialogContent>
          <DialogHeader>
            <DialogTitle>Deactivate Account</DialogTitle>
          </DialogHeader>
          <p className="text-sm text-muted-foreground">
            Are you sure you want to deactivate <span className="font-medium text-foreground">{account?.name}</span>?
          </p>
          <div className="flex justify-end gap-2 pt-4">
            <Button variant="outline" onClick={() => setDeactivateOpen(false)}>Cancel</Button>
            <Button variant="destructive" onClick={handleDeactivate}>Deactivate</Button>
          </div>
        </DialogContent>
      </Dialog>
    </div>
  );
}
```

- [ ] **Step 2: Delete `web/src/components/accounts/AddBalanceDialog.tsx`**

```bash
rm web/src/components/accounts/AddBalanceDialog.tsx
```

- [ ] **Step 3: Update `web/src/hooks/useAccount.ts`** — remove balance history exports

```typescript
import { useQuery } from '@tanstack/react-query';
import { api } from '../lib/api';
import type { AccountData } from './useAccounts';

export function useAccount(id: string) {
  return useQuery<AccountData>({
    queryKey: ['account', id],
    queryFn: () => api.accounts.get(id) as Promise<AccountData>,
  });
}
```

- [ ] **Step 4: Commit**

```bash
git add web/src/pages/AccountDetail.tsx web/src/hooks/useAccount.ts
git rm web/src/components/accounts/AddBalanceDialog.tsx
git commit -m "refactor: AccountDetail now shows positions grid instead of balance history"
```

---

## Task 8: Frontend — Update AddAccountWizard (Optional Position Step)

**Files:**
- Modify: `web/src/components/assets/AddAccountWizard.tsx`
- Modify: `web/src/pages/AddAccount.tsx`

**Interfaces:**
- Consumes: `api.accounts.create`, `api.positions.create`
- Produces: 3-step wizard (type → details → optional position)

- [ ] **Step 1: Rewrite `web/src/components/assets/AddAccountWizard.tsx`**

```tsx
import { useState } from 'react';
import { Button } from '../ui/button';
import { Input } from '../ui/input';
import { Card, CardContent, CardHeader, CardTitle } from '../ui/card';
import { Label } from '../ui/label';
import { Select, SelectContent, SelectItem, SelectTrigger, SelectValue } from '../ui/select';

interface WizardData {
  account_type: string;
  name: string;
  institution: string;
  country: string;
  currency: string;
  detail: string;
}

interface PositionData {
  name: string;
  type: string;
  asset_type: string | null;
  liability_type: string | null;
  value: number;
  currency: string;
}

interface AddAccountWizardProps {
  onComplete: (accountData: WizardData, positionData: PositionData | null) => void;
  onCancel: () => void;
}

const accountTypes = [
  { value: 'current', label: 'Current Account' },
  { value: 'savings', label: 'Savings Account' },
  { value: 'investment', label: 'Investment Account' },
  { value: 'pension', label: 'Pension' },
  { value: 'property', label: 'Property' },
  { value: 'insurance', label: 'Insurance' },
  { value: 'commodity', label: 'Commodity' },
];

const assetTypes = [
  { value: 'cash', label: 'Cash' },
  { value: 'equity', label: 'Equity' },
  { value: 'fixed_income', label: 'Fixed Income' },
  { value: 'real_estate', label: 'Real Estate' },
  { value: 'pension', label: 'Pension' },
  { value: 'commodity', label: 'Commodity' },
  { value: 'alternative', label: 'Alternative' },
];

const countries = [
  { value: 'UK', label: 'UK' },
  { value: 'US', label: 'US' },
  { value: 'CN', label: 'China' },
  { value: 'HK', label: 'Hong Kong' },
  { value: 'SG', label: 'Singapore' },
];

const currencies = [
  { value: 'GBP', label: 'GBP' },
  { value: 'USD', label: 'USD' },
  { value: 'CNY', label: 'CNY' },
  { value: 'HKD', label: 'HKD' },
  { value: 'SGD', label: 'SGD' },
];

export function AddAccountWizard({ onComplete, onCancel }: AddAccountWizardProps) {
  const [step, setStep] = useState(0);
  const [accountData, setAccountData] = useState<WizardData>({
    account_type: 'current',
    name: '',
    institution: '',
    country: 'UK',
    currency: 'GBP',
    detail: '',
  });
  const [addPosition, setAddPosition] = useState(false);
  const [positionData, setPositionData] = useState<PositionData>({
    name: '',
    type: 'asset',
    asset_type: 'cash',
    liability_type: null,
    value: 0,
    currency: 'GBP',
  });

  const handleNext = () => {
    if (step === 0) {
      setStep(1);
    } else if (step === 1) {
      if (!accountData.name.trim() || !accountData.institution.trim()) return;
      setStep(2);
    } else {
      onComplete(accountData, addPosition ? positionData : null);
    }
  };

  const handleBack = () => {
    if (step > 0) setStep(step - 1);
  };

  const handleSkip = () => {
    onComplete(accountData, null);
  };

  return (
    <Card className="max-w-2xl mx-auto">
      <CardHeader>
        <CardTitle>Create Account</CardTitle>
      </CardHeader>
      <CardContent>
        {step === 0 && (
          <div className="space-y-6">
            <div className="space-y-2">
              <Label className="text-sm font-medium">Account Type</Label>
              <div className="grid grid-cols-2 gap-2">
                {accountTypes.map((type) => (
                  <Button
                    key={type.value}
                    variant={accountData.account_type === type.value ? 'default' : 'outline'}
                    className="justify-start"
                    onClick={() => setAccountData({ ...accountData, account_type: type.value })}
                  >
                    {type.label}
                  </Button>
                ))}
              </div>
            </div>
          </div>
        )}

        {step === 1 && (
          <div className="space-y-6">
            <div className="space-y-2">
              <Label htmlFor="name">Account Name</Label>
              <Input
                id="name"
                placeholder="e.g., Barclays Current"
                value={accountData.name}
                onChange={(e) => setAccountData({ ...accountData, name: e.target.value })}
              />
            </div>
            <div className="space-y-2">
              <Label htmlFor="institution">Institution</Label>
              <Input
                id="institution"
                placeholder="e.g., Barclays"
                value={accountData.institution}
                onChange={(e) => setAccountData({ ...accountData, institution: e.target.value })}
              />
            </div>
            <div className="space-y-2">
              <Label>Country</Label>
              <div className="flex flex-wrap gap-2">
                {countries.map((country) => (
                  <Button
                    key={country.value}
                    variant={accountData.country === country.value ? 'default' : 'outline'}
                    size="sm"
                    onClick={() => setAccountData({ ...accountData, country: country.value })}
                  >
                    {country.label}
                  </Button>
                ))}
              </div>
            </div>
            <div className="space-y-2">
              <Label>Currency</Label>
              <div className="flex flex-wrap gap-2">
                {currencies.map((currency) => (
                  <Button
                    key={currency.value}
                    variant={accountData.currency === currency.value ? 'default' : 'outline'}
                    size="sm"
                    onClick={() => setAccountData({ ...accountData, currency: currency.value })}
                  >
                    {currency.label}
                  </Button>
                ))}
              </div>
            </div>
            <div className="space-y-2">
              <Label htmlFor="detail">Account Detail</Label>
              <textarea
                id="detail"
                className="flex min-h-[80px] w-full rounded-md border border-zinc-200 bg-transparent px-3 py-2 text-sm shadow-sm placeholder:text-zinc-500 focus-visible:outline-none focus-visible:ring-1 focus-visible:ring-zinc-950 disabled:cursor-not-allowed disabled:opacity-50 dark:border-zinc-800 dark:placeholder:text-zinc-400 dark:focus-visible:ring-zinc-300"
                placeholder="Additional notes about this account..."
                value={accountData.detail}
                onChange={(e) => setAccountData({ ...accountData, detail: e.target.value })}
              />
            </div>
          </div>
        )}

        {step === 2 && (
          <div className="space-y-6">
            <p className="text-sm text-muted-foreground">Would you like to add your first position to this account?</p>
            <div className="flex gap-2">
              <Button
                variant={addPosition ? 'default' : 'outline'}
                onClick={() => setAddPosition(true)}
              >
                Add Position
              </Button>
              <Button variant={!addPosition ? 'default' : 'outline'} onClick={() => setAddPosition(false)}>
                Skip
              </Button>
            </div>
            {addPosition && (
              <div className="space-y-4 border-t pt-4">
                <div className="space-y-2">
                  <Label>Position Name</Label>
                  <Input
                    placeholder="e.g., Main Savings"
                    value={positionData.name}
                    onChange={(e) => setPositionData({ ...positionData, name: e.target.value })}
                  />
                </div>
                <div className="space-y-2">
                  <Label>Type</Label>
                  <Select value={positionData.type} onValueChange={(v) => setPositionData({ ...positionData, type: v })}>
                    <SelectTrigger>
                      <SelectValue />
                    </SelectTrigger>
                    <SelectContent>
                      <SelectItem value="asset">Asset</SelectItem>
                      <SelectItem value="liability">Liability</SelectItem>
                    </SelectContent>
                  </Select>
                </div>
                {positionData.type === 'asset' && (
                  <div className="space-y-2">
                    <Label>Asset Type</Label>
                    <Select value={positionData.asset_type || ''} onValueChange={(v) => setPositionData({ ...positionData, asset_type: v })}>
                      <SelectTrigger>
                        <SelectValue />
                      </SelectTrigger>
                      <SelectContent>
                        {assetTypes.map((t) => (
                          <SelectItem key={t.value} value={t.value}>{t.label}</SelectItem>
                        ))}
                      </SelectContent>
                    </Select>
                  </div>
                )}
                {positionData.type === 'liability' && (
                  <div className="space-y-2">
                    <Label>Liability Type</Label>
                    <Select value={positionData.liability_type || ''} onValueChange={(v) => setPositionData({ ...positionData, liability_type: v })}>
                      <SelectTrigger>
                        <SelectValue placeholder="Select type" />
                      </SelectTrigger>
                      <SelectContent>
                        <SelectItem value="credit_card">Credit Card</SelectItem>
                        <SelectItem value="mortgage">Mortgage</SelectItem>
                        <SelectItem value="loan">Loan</SelectItem>
                      </SelectContent>
                    </Select>
                  </div>
                )}
                <div className="space-y-2">
                  <Label>Value</Label>
                  <Input
                    type="number"
                    placeholder="0.00"
                    value={positionData.value || ''}
                    onChange={(e) => setPositionData({ ...positionData, value: Number(e.target.value) })}
                  />
                </div>
                <div className="space-y-2">
                  <Label>Currency</Label>
                  <Select value={positionData.currency} onValueChange={(v) => setPositionData({ ...positionData, currency: v })}>
                    <SelectTrigger>
                      <SelectValue />
                    </SelectTrigger>
                    <SelectContent>
                      {currencies.map((c) => (
                        <SelectItem key={c.value} value={c.value}>{c.label}</SelectItem>
                      ))}
                    </SelectContent>
                  </Select>
                </div>
              </div>
            )}
          </div>
        )}

        <div className="flex justify-between mt-6">
          <Button variant="outline" onClick={step === 0 ? onCancel : handleBack}>
            {step === 0 ? 'Cancel' : 'Back'}
          </Button>
          <div className="flex gap-2">
            {step === 2 && (
              <Button variant="outline" onClick={handleSkip}>
                Skip
              </Button>
            )}
            <Button
              onClick={handleNext}
              disabled={step === 1 && (!accountData.name.trim() || !accountData.institution.trim())}
            >
              {step === 2 ? 'Create Account' : 'Next'}
            </Button>
          </div>
        </div>
      </CardContent>
    </Card>
  );
}
```

- [ ] **Step 2: Update `web/src/pages/AddAccount.tsx`**

```tsx
import { useNavigate } from 'react-router-dom';
import { AddAccountWizard } from '../components/assets/AddAccountWizard';
import { api } from '../lib/api';
import { useMutation, useQueryClient } from '@tanstack/react-query';

export function AddAccount() {
  const navigate = useNavigate();
  const queryClient = useQueryClient();

  const mutation = useMutation({
    mutationFn: async ({ accountData, positionData }: any) => {
      const result = await api.accounts.create(accountData) as any;
      if (positionData) {
        await api.positions.create({
          ...positionData,
          account_id: result.account_id,
        });
      }
      return result;
    },
    onSuccess: () => {
      queryClient.invalidateQueries({ queryKey: ['accounts'] });
      navigate('/accounts');
    },
  });

  return (
    <div className="py-8">
      <AddAccountWizard
        onComplete={(accountData, positionData) => mutation.mutate({ accountData, positionData })}
        onCancel={() => navigate('/accounts')}
      />
    </div>
  );
}
```

- [ ] **Step 3: Commit**

```bash
git add web/src/components/assets/AddAccountWizard.tsx web/src/pages/AddAccount.tsx
git commit -m "refactor: AddAccountWizard now has optional position creation step"
```

---

## Task 9: Frontend — Update EditAccountDialog

**Files:**
- Modify: `web/src/components/assets/EditAccountDialog.tsx`

**Interfaces:**
- Consumes: `AccountData` type (slimmed)
- Produces: simplified edit dialog without financial fields

- [ ] **Step 1: Rewrite `web/src/components/assets/EditAccountDialog.tsx`**

```tsx
import { useState, useEffect } from 'react';
import { Button } from '../ui/button';
import { Input } from '../ui/input';
import { Select, SelectContent, SelectItem, SelectTrigger, SelectValue } from '../ui/select';
import { Dialog, DialogContent, DialogHeader, DialogTitle, DialogFooter } from '../ui/dialog';
import type { AccountData } from '../../hooks/useAccounts';

interface EditAccountDialogProps {
  open: boolean;
  onOpenChange: (open: boolean) => void;
  account: AccountData | null;
  onSave: (id: string, data: Partial<AccountData>) => void;
}

export function EditAccountDialog({ open, onOpenChange, account, onSave }: EditAccountDialogProps) {
  const [name, setName] = useState('');
  const [institution, setInstitution] = useState('');
  const [country, setCountry] = useState('');
  const [accountType, setAccountType] = useState('');
  const [currency, setCurrency] = useState('');
  const [detail, setDetail] = useState('');

  useEffect(() => {
    if (account) {
      setName(account.name);
      setInstitution(account.institution || '');
      setCountry(account.country || '');
      setAccountType(account.account_type);
      setCurrency(account.currency);
      setDetail(account.detail || '');
    }
  }, [account, open]);

  const handleSubmit = () => {
    if (account && name && accountType && currency) {
      onSave(account.id, {
        name,
        institution,
        country,
        account_type: accountType,
        currency,
        detail,
      });
      onOpenChange(false);
    }
  };

  return (
    <Dialog open={open} onOpenChange={onOpenChange}>
      <DialogContent>
        <DialogHeader>
          <DialogTitle>Edit Account</DialogTitle>
        </DialogHeader>
        <div className="space-y-4 py-4">
          <div className="space-y-2">
            <label className="text-sm font-medium">Account Name</label>
            <Input
              placeholder="e.g. Main Current Account"
              value={name}
              onChange={(e) => setName(e.target.value)}
            />
          </div>
          <div className="space-y-2">
            <label className="text-sm font-medium">Institution</label>
            <Input
              placeholder="e.g. Barclays, HSBC"
              value={institution}
              onChange={(e) => setInstitution(e.target.value)}
            />
          </div>
          <div className="space-y-2">
            <label className="text-sm font-medium">Country</label>
            <Select value={country} onValueChange={setCountry}>
              <SelectTrigger>
                <SelectValue placeholder="Select country" />
              </SelectTrigger>
              <SelectContent>
                <SelectItem value="UK">UK</SelectItem>
                <SelectItem value="US">US</SelectItem>
                <SelectItem value="CN">China</SelectItem>
              </SelectContent>
            </Select>
          </div>
          <div className="space-y-2">
            <label className="text-sm font-medium">Account Type</label>
            <Select value={accountType} onValueChange={setAccountType}>
              <SelectTrigger>
                <SelectValue placeholder="Select type" />
              </SelectTrigger>
              <SelectContent>
                <SelectItem value="current">Current</SelectItem>
                <SelectItem value="savings">Savings</SelectItem>
                <SelectItem value="investment">Investment</SelectItem>
                <SelectItem value="pension">Pension</SelectItem>
                <SelectItem value="property">Property</SelectItem>
                <SelectItem value="insurance">Insurance</SelectItem>
                <SelectItem value="commodity">Commodity</SelectItem>
              </SelectContent>
            </Select>
          </div>
          <div className="space-y-2">
            <label className="text-sm font-medium">Currency</label>
            <Select value={currency} onValueChange={setCurrency}>
              <SelectTrigger>
                <SelectValue placeholder="Select currency" />
              </SelectTrigger>
              <SelectContent>
                <SelectItem value="GBP">GBP</SelectItem>
                <SelectItem value="USD">USD</SelectItem>
                <SelectItem value="CNY">CNY</SelectItem>
              </SelectContent>
            </Select>
          </div>
          <div className="space-y-2">
            <label className="text-sm font-medium">Account Detail</label>
            <textarea
              className="flex min-h-[80px] w-full rounded-md border border-zinc-200 bg-transparent px-3 py-2 text-sm shadow-sm placeholder:text-zinc-500 focus-visible:outline-none focus-visible:ring-1 focus-visible:ring-zinc-950 disabled:cursor-not-allowed disabled:opacity-50 dark:border-zinc-800 dark:placeholder:text-zinc-400 dark:focus-visible:ring-zinc-300"
              placeholder="Additional notes about this account..."
              value={detail}
              onChange={(e) => setDetail(e.target.value)}
            />
          </div>
        </div>
        <DialogFooter>
          <Button variant="outline" onClick={() => onOpenChange(false)}>Cancel</Button>
          <Button onClick={handleSubmit}>Save</Button>
        </DialogFooter>
      </DialogContent>
    </Dialog>
  );
}
```

- [ ] **Step 2: Commit**

```bash
git add web/src/components/assets/EditAccountDialog.tsx
git commit -m "refactor: EditAccountDialog simplified, removed financial fields"
```

---

## Task 10: Frontend — Update Assets and Liabilities Overview Pages

**Files:**
- Modify: `web/src/pages/Assets.tsx`
- Modify: `web/src/pages/Liabilities.tsx`

**Interfaces:**
- Consumes: `usePositions` hook, asset/liability types configs
- Produces: overview pages aggregated from positions

- [ ] **Step 1: Rewrite `web/src/pages/Assets.tsx`**

```tsx
import { useMemo } from 'react';
import { useNavigate } from 'react-router-dom';
import { useQuery } from '@tanstack/react-query';
import { api } from '../lib/api';
import { useAssetTypes } from '../hooks/useAssetTypes';
import { Card, CardContent, CardHeader, CardTitle } from '../components/ui/card';
import { Skeleton } from '../components/ui/skeleton';

export function Assets() {
  const { data: positionsData, isLoading: isLoadingPositions } = useQuery({
    queryKey: ['positions'],
    queryFn: () => api.positions.list() as any,
  });
  const { data: assetTypesConfig, isLoading: isLoadingTypes } = useAssetTypes();
  const navigate = useNavigate();

  const assetTypeStats = useMemo(() => {
    if (!positionsData || !assetTypesConfig) return [];

    const positions = positionsData.positions || [];
    const assetTypes = assetTypesConfig.asset_types;

    return Object.entries(assetTypes).map(([key, assetType]) => {
      let total = 0;
      const count = positions.filter((p: any) => p.asset_type === key && p.type === 'asset').length;

      positions.forEach((pos: any) => {
        if (pos.asset_type === key && pos.type === 'asset') {
          const sign = assetType.negative ? -1 : 1;
          total += pos.value * sign;
        }
      });

      return {
        key,
        name: assetType.name,
        icon: assetType.icon,
        total,
        count,
        negative: assetType.negative,
      };
    });
  }, [positionsData, assetTypesConfig]);

  if (isLoadingPositions || isLoadingTypes) {
    return (
      <div className="space-y-6">
        <Skeleton className="h-10 w-48" />
        <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-3 gap-4">
          <Skeleton className="h-40" />
          <Skeleton className="h-40" />
          <Skeleton className="h-40" />
        </div>
      </div>
    );
  }

  return (
    <div className="space-y-6">
      <h1 className="text-2xl font-bold">Assets</h1>

      <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-3 gap-4">
        {assetTypeStats.map((stat) => (
          <Card
            key={stat.key}
            className="cursor-pointer hover:shadow-md transition-shadow"
            onClick={() => navigate(`/assets/${stat.key}`)}
          >
            <CardHeader className="flex flex-row items-center justify-between space-y-0 pb-2">
              <CardTitle className="text-sm font-medium">{stat.name}</CardTitle>
              <span className="text-2xl">{stat.icon}</span>
            </CardHeader>
            <CardContent>
              <div className="text-2xl font-bold">
                {new Intl.NumberFormat('en-US', {
                  style: 'currency',
                  currency: 'GBP',
                }).format(stat.total)}
              </div>
              <p className="text-xs text-muted-foreground">
                {stat.count} position{stat.count !== 1 ? 's' : ''}
              </p>
            </CardContent>
          </Card>
        ))}
      </div>
    </div>
  );
}
```

- [ ] **Step 2: Rewrite `web/src/pages/Liabilities.tsx`**

```tsx
import { useMemo } from 'react';
import { useNavigate } from 'react-router-dom';
import { useQuery } from '@tanstack/react-query';
import { api } from '../lib/api';
import { useLiabilityTypes } from '../hooks/useLiabilityTypes';
import { Card, CardContent, CardHeader, CardTitle } from '../components/ui/card';
import { Skeleton } from '../components/ui/skeleton';

export function Liabilities() {
  const { data: positionsData, isLoading: isLoadingPositions } = useQuery({
    queryKey: ['positions'],
    queryFn: () => api.positions.list() as any,
  });
  const { data: liabilityTypesConfig, isLoading: isLoadingTypes } = useLiabilityTypes();
  const navigate = useNavigate();

  const liabilityTypeStats = useMemo(() => {
    if (!positionsData || !liabilityTypesConfig) return [];

    const positions = positionsData.positions || [];
    const liabilityTypes = liabilityTypesConfig.liability_types;

    return Object.entries(liabilityTypes).map(([key, liabilityType]) => {
      let total = 0;
      const count = positions.filter((p: any) => p.liability_type === key && p.type === 'liability').length;

      positions.forEach((pos: any) => {
        if (pos.liability_type === key && pos.type === 'liability') {
          total += Math.abs(pos.value);
        }
      });

      return {
        key,
        name: liabilityType.name,
        icon: liabilityType.icon,
        total,
        count,
        negative: liabilityType.negative,
      };
    });
  }, [positionsData, liabilityTypesConfig]);

  if (isLoadingPositions || isLoadingTypes) {
    return (
      <div className="space-y-6">
        <Skeleton className="h-10 w-48" />
        <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-3 gap-4">
          <Skeleton className="h-40" />
          <Skeleton className="h-40" />
          <Skeleton className="h-40" />
        </div>
      </div>
    );
  }

  return (
    <div className="space-y-6">
      <h1 className="text-2xl font-bold">Liabilities</h1>

      <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-3 gap-4">
        {liabilityTypeStats.map((stat) => (
          <Card
            key={stat.key}
            className="cursor-pointer hover:shadow-md transition-shadow"
            onClick={() => navigate(`/liabilities/${stat.key}`)}
          >
            <CardHeader className="flex flex-row items-center justify-between space-y-0 pb-2">
              <CardTitle className="text-sm font-medium">{stat.name}</CardTitle>
              <span className="text-2xl">{stat.icon}</span>
            </CardHeader>
            <CardContent>
              <div className="text-2xl font-bold">
                {new Intl.NumberFormat('en-US', {
                  style: 'currency',
                  currency: 'GBP',
                }).format(stat.total)}
              </div>
              <p className="text-xs text-muted-foreground">
                {stat.count} position{stat.count !== 1 ? 's' : ''}
              </p>
            </CardContent>
          </Card>
        ))}
      </div>
    </div>
  );
}
```

- [ ] **Step 3: Commit**

```bash
git add web/src/pages/Assets.tsx web/src/pages/Liabilities.tsx
git commit -m "refactor: Assets and Liabilities pages now aggregate from positions"
```

---

## Task 11: Frontend — Update AssetAccounts and LiabilityAccounts Pages

**Files:**
- Modify: `web/src/pages/AssetAccounts.tsx`
- Modify: `web/src/pages/LiabilityAccounts.tsx`

**Interfaces:**
- Consumes: `usePositions` hook
- Produces: filtered position lists by asset/liability type

- [ ] **Step 1: Rewrite `web/src/pages/AssetAccounts.tsx`**

```tsx
import { useMemo } from 'react';
import { useParams, useNavigate } from 'react-router-dom';
import { useQuery } from '@tanstack/react-query';
import { api } from '../lib/api';
import { useAssetTypes } from '../hooks/useAssetTypes';
import { Card, CardContent, CardHeader, CardTitle } from '../components/ui/card';
import { Button } from '../components/ui/button';
import { Skeleton } from '../components/ui/skeleton';

export function AssetAccounts() {
  const { assetType } = useParams<{ assetType: string }>();
  const navigate = useNavigate();
  const { data: positionsData, isLoading: isLoadingPositions } = useQuery({
    queryKey: ['positions'],
    queryFn: () => api.positions.list() as any,
  });
  const { data: assetTypesConfig, isLoading: isLoadingTypes } = useAssetTypes();

  const assetTypeConfig = assetTypesConfig?.asset_types?.[assetType || ''];

  const filteredPositions = useMemo(() => {
    if (!positionsData || !assetType) return [];
    return (positionsData.positions || []).filter(
      (p: any) => p.asset_type === assetType && p.type === 'asset'
    );
  }, [positionsData, assetType]);

  if (isLoadingPositions || isLoadingTypes) {
    return (
      <div className="space-y-6">
        <Skeleton className="h-10 w-48" />
        <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-3 gap-4">
          <Skeleton className="h-32" />
          <Skeleton className="h-32" />
          <Skeleton className="h-32" />
        </div>
      </div>
    );
  }

  return (
    <div className="space-y-6">
      <div className="flex items-center gap-4">
        <Button variant="ghost" onClick={() => navigate('/assets')}>
          ← Back
        </Button>
        <div>
          <h1 className="text-2xl font-bold">{assetTypeConfig?.name || assetType}</h1>
          <p className="text-sm text-muted-foreground">
            {filteredPositions.length} position{filteredPositions.length !== 1 ? 's' : ''}
          </p>
        </div>
      </div>

      {filteredPositions.length > 0 ? (
        <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-3 gap-4">
          {filteredPositions.map((pos: any) => (
            <Card
              key={pos.id}
              className="cursor-pointer hover:shadow-md transition-shadow"
              onClick={() => navigate(`/positions/${pos.id}`)}
            >
              <CardHeader className="flex flex-row items-center justify-between space-y-0 pb-2">
                <CardTitle className="text-sm font-medium">{pos.name}</CardTitle>
                <span className="text-xs px-2 py-1 rounded bg-green-100 text-green-700">Asset</span>
              </CardHeader>
              <CardContent>
                <div className="text-2xl font-bold">
                  {new Intl.NumberFormat('en-US', {
                    style: 'currency',
                    currency: pos.currency,
                  }).format(pos.value)}
                </div>
              </CardContent>
            </Card>
          ))}
        </div>
      ) : (
        <p className="text-center text-muted-foreground py-8">No positions found</p>
      )}
    </div>
  );
}
```

- [ ] **Step 2: Rewrite `web/src/pages/LiabilityAccounts.tsx`**

```tsx
import { useMemo } from 'react';
import { useParams, useNavigate } from 'react-router-dom';
import { useQuery } from '@tanstack/react-query';
import { api } from '../lib/api';
import { useLiabilityTypes } from '../hooks/useLiabilityTypes';
import { Card, CardContent, CardHeader, CardTitle } from '../components/ui/card';
import { Button } from '../components/ui/button';
import { Skeleton } from '../components/ui/skeleton';

export function LiabilityAccounts() {
  const { liabilityType } = useParams<{ liabilityType: string }>();
  const navigate = useNavigate();
  const { data: positionsData, isLoading: isLoadingPositions } = useQuery({
    queryKey: ['positions'],
    queryFn: () => api.positions.list() as any,
  });
  const { data: liabilityTypesConfig, isLoading: isLoadingTypes } = useLiabilityTypes();

  const liabilityTypeConfig = liabilityTypesConfig?.liability_types?.[liabilityType || ''];

  const filteredPositions = useMemo(() => {
    if (!positionsData || !liabilityType) return [];
    return (positionsData.positions || []).filter(
      (p: any) => p.liability_type === liabilityType && p.type === 'liability'
    );
  }, [positionsData, liabilityType]);

  if (isLoadingPositions || isLoadingTypes) {
    return (
      <div className="space-y-6">
        <Skeleton className="h-10 w-48" />
        <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-3 gap-4">
          <Skeleton className="h-32" />
          <Skeleton className="h-32" />
          <Skeleton className="h-32" />
        </div>
      </div>
    );
  }

  return (
    <div className="space-y-6">
      <div className="flex items-center gap-4">
        <Button variant="ghost" onClick={() => navigate('/liabilities')}>
          ← Back
        </Button>
        <div>
          <h1 className="text-2xl font-bold">{liabilityTypeConfig?.name || liabilityType}</h1>
          <p className="text-sm text-muted-foreground">
            {filteredPositions.length} position{filteredPositions.length !== 1 ? 's' : ''}
          </p>
        </div>
      </div>

      {filteredPositions.length > 0 ? (
        <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-3 gap-4">
          {filteredPositions.map((pos: any) => (
            <Card
              key={pos.id}
              className="cursor-pointer hover:shadow-md transition-shadow"
              onClick={() => navigate(`/positions/${pos.id}`)}
            >
              <CardHeader className="flex flex-row items-center justify-between space-y-0 pb-2">
                <CardTitle className="text-sm font-medium">{pos.name}</CardTitle>
                <span className="text-xs px-2 py-1 rounded bg-red-100 text-red-700">Liability</span>
              </CardHeader>
              <CardContent>
                <div className="text-2xl font-bold">
                  {new Intl.NumberFormat('en-US', {
                    style: 'currency',
                    currency: pos.currency,
                  }).format(pos.value)}
                </div>
              </CardContent>
            </Card>
          ))}
        </div>
      ) : (
        <p className="text-center text-muted-foreground py-8">No positions found</p>
      )}
    </div>
  );
}
```

- [ ] **Step 3: Commit**

```bash
git add web/src/pages/AssetAccounts.tsx web/src/pages/LiabilityAccounts.tsx
git commit -m "refactor: AssetAccounts and LiabilityAccounts now show positions"
```

---

## Task 12: Frontend — Update AccountCardGrid and Register Position Route

**Files:**
- Modify: `web/src/components/accounts/AccountCardGrid.tsx`
- Modify: `web/src/App.tsx` (or router file)

**Interfaces:**
- Consumes: slimmed `AccountData` type
- Produces: account cards without balance, position route registered

- [ ] **Step 1: Update `web/src/components/accounts/AccountCardGrid.tsx`**

```tsx
import { useNavigate } from 'react-router-dom';
import { Card, CardContent, CardHeader, CardTitle } from '../ui/card';

interface Account {
  id: string;
  name: string;
  account_type: string;
  currency: string;
  is_active: boolean;
}

interface AccountCardGridProps {
  accounts: Account[];
}

export function AccountCardGrid({ accounts }: AccountCardGridProps) {
  const navigate = useNavigate();

  if (accounts.length === 0) {
    return (
      <div className="text-center py-8 text-muted-foreground">
        No accounts found
      </div>
    );
  }

  return (
    <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-3 gap-4">
      {accounts.map((account) => (
        <Card
          key={account.id}
          className="cursor-pointer hover:shadow-md transition-shadow"
          onClick={() => navigate(`/accounts/${account.id}`)}
        >
          <CardHeader className="flex flex-row items-center justify-between space-y-0 pb-2">
            <CardTitle className="text-sm font-medium">{account.name}</CardTitle>
            <span className="text-xs px-2 py-1 rounded bg-muted">{account.account_type}</span>
          </CardHeader>
          <CardContent>
            <div className="flex items-center justify-between">
              <span className={`text-xs px-2 py-0.5 rounded-full font-medium ${
                account.is_active
                  ? 'bg-green-100 text-green-700'
                  : 'bg-zinc-100 text-zinc-600'
              }`}>
                {account.is_active ? 'Active' : 'Inactive'}
              </span>
            </div>
          </CardContent>
        </Card>
      ))}
    </div>
  );
}
```

- [ ] **Step 2: Find and update the router file to add the `/positions/:id` route**

Search for the router configuration:

```bash
grep -r "Route" web/src/App.tsx web/src/main.tsx web/src/router.tsx 2>/dev/null | head -5
```

Then add the PositionDetail route. Based on the existing pattern, add to the router:

```tsx
import { PositionDetail } from './pages/PositionDetail';

// In the routes section, add:
<Route path="/positions/:id" element={<PositionDetail />} />
```

- [ ] **Step 3: Commit**

```bash
git add web/src/components/accounts/AccountCardGrid.tsx
git commit -m "refactor: AccountCardGrid simplified, removed balance display"
```

---

## Task 13: Final Verification

- [ ] **Step 1: Start backend and verify API**

```bash
cd /Users/wei/aiproject/opencode/miniFi
uvicorn src.api.app:create_app --factory --reload
```

Verify:
- `GET /api/accounts` returns accounts without financial fields
- `GET /api/positions` returns positions
- `POST /api/accounts` creates account
- `POST /api/positions` creates position with auto-history
- `GET /api/dashboard` returns net worth from positions

- [ ] **Step 2: Start frontend and verify UI**

```bash
cd /Users/wei/aiproject/opencode/miniFi/web
npm run dev
```

Verify:
- Account list page loads
- Create account wizard works (3 steps)
- Account detail shows positions
- Position detail shows history
- Assets/Liabilities pages aggregate from positions

- [ ] **Step 3: Commit any final fixes**

```bash
git add -A
git commit -m "fix: final adjustments for account-position refactor"
```
