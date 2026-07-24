# Reactive Account (Read-Only) Implementation Plan

> **For agentic workers:** REQUIRED SUB-SKILL: Use superpowers:subagent-driven-development (recommended) or superpowers:executing-plans to implement this plan task-by-task. Steps use checkbox (`- [ ]`) syntax for tracking.

**Goal:** Add `is_readonly` flag to accounts that blocks all mutations when enabled.

**Architecture:** Backend-only enforcement — check `account.is_readonly` at the start of every mutation endpoint. Frontend disables controls and shows lock icon.

**Tech Stack:** FastAPI, SQLAlchemy, SQLite, React, TypeScript

## Global Constraints

- SQLite database at `data/miniFi.db`
- Alembic migrations with chain revision IDs (format: `xxxxxxxxxxxx`)
- Backend tests in `tests/` using pytest
- Frontend in `web/` using React + TypeScript + Vite

---

### Task 1: Database Migration + Model Change

**Files:**
- Create: `alembic/versions/l0m1n2o3p4q5_add_is_readonly.py`
- Modify: `src/core/models.py:22`

**Interfaces:**
- Consumes: existing `accounts` table schema
- Produces: `is_readonly` column on `accounts` table

- [ ] **Step 1: Create migration file**

```python
"""add is_readonly to accounts

Revision ID: l0m1n2o3p4q5
Revises: k0l1m2n3o4p5
Create Date: 2026-07-19

"""
from typing import Sequence, Union

from alembic import op
import sqlalchemy as sa


revision: str = 'l0m1n2o3p4q5'
down_revision: Union[str, Sequence[str], None] = 'k0l1m2n3o4p5'
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


def upgrade() -> None:
    op.add_column('accounts', sa.Column('is_readonly', sa.Boolean(), nullable=False, server_default='0'))


def downgrade() -> None:
    op.drop_column('accounts', 'is_readonly')
```

- [ ] **Step 2: Add column to Account model**

```python
# src/core/models.py, line 22
is_readonly = Column(Boolean, nullable=False, default=False)
```

- [ ] **Step 3: Run migration**

```bash
cd /Users/wei/aiproject/opencode/miniFi && alembic upgrade head
```

- [ ] **Step 4: Commit**

```bash
git add alembic/versions/l0m1n2o3p4q5_add_is_readonly.py src/core/models.py
git commit -m "feat: add is_readonly column to accounts"
```

---

### Task 2: Backend — Account Routes Readonly Checks

**Files:**
- Modify: `src/api/routes/accounts.py`

**Interfaces:**
- Consumes: `Account.is_readonly` field
- Produces: 403 responses on readonly violations

- [ ] **Step 1: Add readonly check to account mutations**

In `src/api/routes/accounts.py`, add helper function:

```python
def _check_account_readonly(account):
    if account.is_readonly:
        raise HTTPException(status_code=403, detail="Account is read-only")
```

Add call to these endpoints (after fetching account, before mutation):
- `update_account` (line ~63)
- `delete_account` (line ~101)
- `deactivate_account` (line ~78)
- `activate_account` (line ~88)

- [ ] **Step 2: Add readonly toggle endpoint**

```python
@router.put("/api/accounts/{account_id}/readonly")
def toggle_readonly(account_id: str, data: dict):
    with get_session() as session:
        account = session.query(Account).filter(Account.id == account_id).first()
        if not account:
            raise HTTPException(status_code=404, detail="Account not found")
        account.is_readonly = data.get("is_readonly", False)
        account.updated_at = datetime.now().isoformat()
        session.commit()
        return {"status": "updated", "account_id": account_id, "is_readonly": account.is_readonly}
```

- [ ] **Step 3: Add is_readonly to account dict**

In `_account_to_dict()`:

```python
def _account_to_dict(account: Account) -> dict:
    return {
        ...
        "is_readonly": account.is_readonly,
    }
```

- [ ] **Step 4: Run tests**

```bash
cd /Users/wei/aiproject/opencode/miniFi && python -m pytest tests/ -v
```

- [ ] **Step 5: Commit**

```bash
git add src/api/routes/accounts.py
git commit -m "feat: add readonly checks to account routes"
```

---

### Task 3: Backend — Position Routes Readonly Checks

**Files:**
- Modify: `src/api/routes/positions.py`

**Interfaces:**
- Consumes: `Account.is_readonly` via `Position.account_id`
- Produces: 403 responses on readonly violations

- [ ] **Step 1: Add import and helper**

```python
from src.core.models import Position, PositionHistory, Account

def _check_account_readonly(session, account_id):
    account = session.query(Account).filter(Account.id == account_id).first()
    if account and account.is_readonly:
        raise HTTPException(status_code=403, detail="Account is read-only")
```

- [ ] **Step 2: Add checks to position mutations**

Add `_check_account_readonly(session, data["account_id"])` to:
- `create_position` (line ~33, after session, before creating position)

For update/delete, fetch position first then check:

```python
@router.put("/api/positions/{position_id}")
def update_position(position_id: str, data: dict):
    with get_session() as session:
        position = session.query(Position).filter(Position.id == position_id).first()
        if not position:
            raise HTTPException(status_code=404, detail="Position not found")
        _check_account_readonly(session, position.account_id)
        # ... rest of logic
```

Apply same pattern to:
- `update_position`
- `delete_position`
- `add_position_history`
- `delete_position_history`

- [ ] **Step 3: Run tests**

```bash
cd /Users/wei/aiproject/opencode/miniFi && python -m pytest tests/ -v
```

- [ ] **Step 4: Commit**

```bash
git add src/api/routes/positions.py
git commit -m "feat: add readonly checks to position routes"
```

---

### Task 4: Backend Tests

**Files:**
- Create: `tests/test_readonly.py`

**Interfaces:**
- Consumes: Account and Position API endpoints
- Produces: Test coverage for readonly functionality

- [ ] **Step 1: Write test file**

```python
import pytest
from src.core.db import get_session
from src.core.models import Account, Position, Base
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker


@pytest.fixture
def db():
    engine = create_engine("sqlite:///:memory:")
    Base.metadata.create_all(engine)
    Session = sessionmaker(bind=engine)
    session = Session()
    yield session
    session.close()


@pytest.fixture
def readonly_account(db):
    account = Account(
        id="acc_test_readonly",
        name="Readonly Account",
        institution="Test",
        account_type="current",
        is_readonly=True,
    )
    db.add(account)
    db.commit()
    return account


@pytest.fixture
def writable_account(db):
    account = Account(
        id="acc_test_writable",
        name="Writable Account",
        institution="Test",
        account_type="current",
        is_readonly=False,
    )
    db.add(account)
    db.commit()
    return account


def test_readonly_account_update_fails(db, readonly_account):
    from fastapi.testclient import TestClient
    from src.api.app import create_app

    app = create_app()
    client = TestClient(app)

    response = client.put(
        f"/api/accounts/{readonly_account.id}",
        json={"name": "New Name"},
    )
    assert response.status_code == 403
    assert response.json()["detail"] == "Account is read-only"


def test_readonly_account_delete_fails(db, readonly_account):
    from fastapi.testclient import TestClient
    from src.api.app import create_app

    app = create_app()
    client = TestClient(app)

    response = client.delete(f"/api/accounts/{readonly_account.id}")
    assert response.status_code == 403


def test_readonly_account_position_create_fails(db, readonly_account):
    from fastapi.testclient import TestClient
    from src.api.app import create_app

    app = create_app()
    client = TestClient(app)

    response = client.post(
        "/api/positions",
        json={
            "account_id": readonly_account.id,
            "name": "Test Position",
            "type": "asset",
        },
    )
    assert response.status_code == 403


def test_readonly_toggle_works(db, writable_account):
    from fastapi.testclient import TestClient
    from src.api.app import create_app

    app = create_app()
    client = TestClient(app)

    response = client.put(
        f"/api/accounts/{writable_account.id}/readonly",
        json={"is_readonly": True},
    )
    assert response.status_code == 200
    assert response.json()["is_readonly"] is True


def test_writable_account_allows_mutations(db, writable_account):
    from fastapi.testclient import TestClient
    from src.api.app import create_app

    app = create_app()
    client = TestClient(app)

    response = client.put(
        f"/api/accounts/{writable_account.id}",
        json={"name": "Updated Name"},
    )
    assert response.status_code == 200
```

- [ ] **Step 2: Run tests**

```bash
cd /Users/wei/aiproject/opencode/miniFi && python -m pytest tests/test_readonly.py -v
```

- [ ] **Step 3: Commit**

```bash
git add tests/test_readonly.py
git commit -m "test: add readonly account tests"
```

---

### Task 5: Frontend — TypeScript Types + API Client

**Files:**
- Modify: `web/src/hooks/useAccounts.ts`
- Modify: `web/src/lib/api.ts`

**Interfaces:**
- Consumes: `is_readonly` field from API
- Produces: Updated TypeScript types and API methods

- [ ] **Step 1: Update AccountData type**

```typescript
// web/src/hooks/useAccounts.ts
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
  is_readonly: boolean;  // ADD THIS
  created_at: string;
  updated_at?: string | null;
}
```

- [ ] **Step 2: Add toggleReadonly method to API**

```typescript
// web/src/lib/api.ts, in accounts namespace
async toggleReadonly(id: string, isReadonly: boolean): Promise<any> {
  return this.request(`/api/accounts/${id}/readonly`, {
    method: 'PUT',
    body: JSON.stringify({ is_readonly: isReadonly }),
  });
},
```

- [ ] **Step 3: Build and verify**

```bash
cd /Users/wei/aiproject/opencode/miniFi/web && npx tsc --noEmit
```

- [ ] **Step 4: Commit**

```bash
git add web/src/hooks/useAccounts.ts web/src/lib/api.ts
git commit -m "feat: add is_readonly to frontend types and API"
```

---

### Task 6: Frontend — AccountDetail Page

**Files:**
- Modify: `web/src/pages/AccountDetail.tsx`

**Interfaces:**
- Consumes: `AccountData.is_readonly`, `api.accounts.toggleReadonly`
- Produces: Lock icon, disabled controls, toggle button

- [ ] **Step 1: Add lock icon and disabled state**

In AccountDetail.tsx:
- Import `Lock` icon from lucide-react
- Show lock icon next to account name when `account.is_readonly`
- Disable edit/delete buttons when `account.is_readonly`
- Add "Toggle Read-Only" button in account actions section

- [ ] **Step 2: Build and verify**

```bash
cd /Users/wei/aiproject/opencode/miniFi/web && npx vite build
```

- [ ] **Step 3: Commit**

```bash
git add web/src/pages/AccountDetail.tsx
git commit -m "feat: add readonly UI to AccountDetail"
```

---

### Task 7: Frontend — PositionDetail Page

**Files:**
- Modify: `web/src/pages/PositionDetail.tsx`

**Interfaces:**
- Consumes: Parent account's `is_readonly` status
- Produces: Disabled controls when account is readonly

- [ ] **Step 1: Fetch parent account and check readonly**

- Import `useAccount` hook
- Fetch account using `position.account_id`
- Disable edit/delete controls when `account.is_readonly`

- [ ] **Step 2: Build and verify**

```bash
cd /Users/wei/aiproject/opencode/miniFi/web && npx vite build
```

- [ ] **Step 3: Commit**

```bash
git add web/src/pages/PositionDetail.tsx
git commit -m "feat: add readonly check to PositionDetail"
```

---

### Task 8: Frontend — AddAccountWizard

**Files:**
- Modify: `web/src/components/assets/AddAccountWizard.tsx`

**Interfaces:**
- Consumes: WizardData type
- Produces: Optional readonly toggle in step 1

- [ ] **Step 1: Add readonly toggle to WizardData**

```typescript
interface WizardData {
  account_type: string;
  name: string;
  institution: string;
  country: string;
  currency: string;
  detail: string;
  is_readonly: boolean;  // ADD THIS
}
```

- [ ] **Step 2: Add toggle UI in step 1**

Add a "Read-Only" toggle button in the account details step.

- [ ] **Step 3: Pass is_readonly to onComplete**

Update the `onComplete` call to include `is_readonly`.

- [ ] **Step 4: Build and verify**

```bash
cd /Users/wei/aiproject/opencode/miniFi/web && npx vite build
```

- [ ] **Step 5: Commit**

```bash
git add web/src/components/assets/AddAccountWizard.tsx
git commit -m "feat: add readonly option to AddAccountWizard"
```

---

### Task 9: Final Verification

**Files:**
- None (verification only)

**Interfaces:**
- Consumes: All previous tasks
- Produces: Verified working feature

- [ ] **Step 1: Run all backend tests**

```bash
cd /Users/wei/aiproject/opencode/miniFi && python -m pytest tests/ -v
```

- [ ] **Step 2: Build frontend**

```bash
cd /Users/wei/aiproject/opencode/miniFi/web && npx vite build
```

- [ ] **Step 3: Rebuild Docker containers**

```bash
cd /Users/wei/aiproject/opencode/miniFi && docker compose build && docker compose up -d
```

- [ ] **Step 4: Manual verification**

- Create account with readonly enabled
- Try to edit account → should fail with 403
- Try to add position → should fail with 403
- Toggle readonly off
- Verify edits work again

- [ ] **Step 5: Commit final state**

```bash
git add -A && git commit -m "feat: complete reactive account readonly feature"
```
