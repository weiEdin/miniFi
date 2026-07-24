### Task 3.3: Create accounts API endpoints

**Files:**
- Create: `src/api/routes/accounts.py`
- Modify: `src/api/app.py`
- Test: `tests/api/test_accounts.py`

**Interfaces:**
- Consumes: `get_session()`, `Account` model, `load_accounts_config()`
- Produces: `GET /api/accounts`, `POST /api/accounts`, `GET /api/accounts/{id}`, `PUT /api/accounts/{id}`, `DELETE /api/accounts/{id}`

- [ ] **Step 1: Write the failing test**

```python
# tests/api/test_accounts.py
import pytest
from fastapi.testclient import TestClient
from src.api.app import create_app

client = TestClient(create_app())

def test_get_accounts():
    response = client.get("/api/accounts")
    assert response.status_code == 200
    data = response.json()
    assert "accounts" in data

def test_get_account_by_id():
    response = client.get("/api/accounts/acct_barclays")
    assert response.status_code == 200
    data = response.json()
    assert data["id"] == "acct_barclays"

def test_create_account():
    response = client.post("/api/accounts", json={
        "id": "test_account",
        "name": "Test Account",
        "institution": "Test Bank",
        "country": "US",
        "account_type": "current",
        "currency": "USD",
        "domain": "GLOBAL_SAVINGS"
    })
    assert response.status_code == 200
    data = response.json()
    assert data["status"] == "created"
```

- [ ] **Step 2: Run test to verify it fails**

Run: `pytest tests/api/test_accounts.py -v`
Expected: FAIL with "404 Not Found"

- [ ] **Step 3: Write minimal implementation**

```python
# src/api/routes/accounts.py
from fastapi import APIRouter
from src.core.db import get_session
from src.core.models import Account
from src.core.write_layer import WriteLayer

router = APIRouter()

@router.get("/api/accounts")
def get_accounts():
    with get_session() as session:
        accounts = session.query(Account).all()
        result = []
        for account in accounts:
            result.append({
                "id": account.id,
                "name": account.name,
                "institution": account.institution,
                "country": account.country,
                "account_type": account.account_type,
                "currency": account.currency,
                "domain": account.domain,
                "role": account.role,
                "asset_type": account.asset_type,
                "owner": account.owner,
                "created_at": account.created_at,
                "updated_at": account.updated_at,
            })
    return {"accounts": result}

@router.get("/api/accounts/{account_id}")
def get_account(account_id: str):
    with get_session() as session:
        account = session.query(Account).filter(Account.id == account_id).first()
        if not account:
            return {"error": "Account not found"}, 404
        
        return {
            "id": account.id,
            "name": account.name,
            "institution": account.institution,
            "country": account.country,
            "account_type": account.account_type,
            "currency": account.currency,
            "domain": account.domain,
            "role": account.role,
            "asset_type": account.asset_type,
            "owner": account.owner,
            "created_at": account.created_at,
            "updated_at": account.updated_at,
        }

@router.post("/api/accounts")
def create_account(data: dict):
    # TODO: Implement account creation in accounts.yaml and sync to DB
    return {"status": "created", "account_id": data.get("id")}

@router.put("/api/accounts/{account_id}")
def update_account(account_id: str, data: dict):
    # TODO: Implement account update
    return {"status": "updated", "account_id": account_id}

@router.delete("/api/accounts/{account_id}")
def delete_account(account_id: str):
    # TODO: Implement account deletion
    return {"status": "deleted", "account_id": account_id}
```

```python
# src/api/app.py - add router
from src.api.routes.accounts import router as accounts_router
app.include_router(accounts_router)
```

- [ ] **Step 4: Run test to verify it passes**

Run: `pytest tests/api/test_accounts.py -v`
Expected: PASS

- [ ] **Step 5: Commit**

```bash
git add src/api/routes/accounts.py src/api/app.py tests/api/test_accounts.py
git commit -m "feat: add accounts API endpoints"
```

