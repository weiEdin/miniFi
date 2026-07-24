### Task 3.2: Create rule instances API endpoints

**Files:**
- Create: `src/api/routes/rule_instances.py`
- Modify: `src/api/app.py`
- Test: `tests/api/test_rule_instances.py`

**Interfaces:**
- Consumes: `WriteLayer.write_rule_instance()`, `WriteLayer.delete_rule_instance()`, `load_accounts_config()`
- Produces: `GET /api/rule-instances`, `POST /api/rule-instances`, `PUT /api/rule-instances/{id}`, `DELETE /api/rule-instances/{id}`

- [ ] **Step 1: Write the failing test**

```python
# tests/api/test_rule_instances.py
import pytest
from fastapi.testclient import TestClient
from src.api.app import create_app

client = TestClient(create_app())

def test_get_rule_instances():
    response = client.get("/api/rule-instances")
    assert response.status_code == 200
    data = response.json()
    assert "rule_instances" in data

def test_get_rule_instances_by_account():
    response = client.get("/api/rule-instances?account_id=acct_barclays")
    assert response.status_code == 200
    data = response.json()
    assert "rule_instances" in data

def test_create_rule_instance():
    response = client.post("/api/rule-instances", json={
        "account_id": "acct_barclays",
        "rule_id": "balance_below",
        "value": 400
    })
    assert response.status_code == 200
    data = response.json()
    assert data["status"] == "created"
```

- [ ] **Step 2: Run test to verify it fails**

Run: `pytest tests/api/test_rule_instances.py -v`
Expected: FAIL with "404 Not Found"

- [ ] **Step 3: Write minimal implementation**

```python
# src/api/routes/rule_instances.py
from fastapi import APIRouter
from src.core.config import load_accounts_config
from src.core.write_layer import WriteLayer

router = APIRouter()

@router.get("/api/rule-instances")
def get_rule_instances(account_id: str | None = None):
    config = load_accounts_config()
    rule_instances = []
    
    for account in config.accounts:
        if account_id and account.id != account_id:
            continue
        if account.rules:
            if account.rules.alerts:
                if account.rules.alerts.balance_below is not None:
                    rule_instances.append({
                        "id": f"{account.id}_balance_below",
                        "account_id": account.id,
                        "rule_id": "balance_below",
                        "value": account.rules.alerts.balance_below
                    })
                if account.rules.alerts.balance_critical is not None:
                    rule_instances.append({
                        "id": f"{account.id}_balance_critical",
                        "account_id": account.id,
                        "rule_id": "balance_critical",
                        "value": account.rules.alerts.balance_critical
                    })
            if account.rules.staleness_days is not None:
                rule_instances.append({
                    "id": f"{account.id}_staleness_days",
                    "account_id": account.id,
                    "rule_id": "staleness_days",
                    "value": account.rules.staleness_days
                })
    
    return {"rule_instances": rule_instances}

@router.post("/api/rule-instances")
def create_rule_instance(data: dict):
    account_id = data.get("account_id")
    rule_id = data.get("rule_id")
    value = data.get("value")
    
    if not all([account_id, rule_id, value]):
        return {"error": "account_id, rule_id, and value are required"}, 400
    
    instance_id = WriteLayer.write_rule_instance(account_id, rule_id, value)
    return {"id": instance_id, "status": "created"}

@router.put("/api/rule-instances/{instance_id}")
def update_rule_instance(instance_id: str, data: dict):
    # instance_id format: "{account_id}_{rule_id}"
    parts = instance_id.rsplit("_", 1)
    if len(parts) != 2:
        return {"error": "Invalid instance_id format"}, 400
    
    account_id, rule_id = parts
    value = data.get("value")
    
    WriteLayer.write_rule_instance(account_id, rule_id, value)
    return {"id": instance_id, "status": "updated"}

@router.delete("/api/rule-instances/{instance_id}")
def delete_rule_instance(instance_id: str):
    parts = instance_id.rsplit("_", 1)
    if len(parts) != 2:
        return {"error": "Invalid instance_id format"}, 400
    
    account_id, rule_id = parts
    WriteLayer.delete_rule_instance(account_id, rule_id)
    return {"id": instance_id, "status": "deleted"}
```

```python
# src/api/app.py - add router
from src.api.routes.rule_instances import router as rule_instances_router
app.include_router(rule_instances_router)
```

- [ ] **Step 4: Run test to verify it passes**

Run: `pytest tests/api/test_rule_instances.py -v`
Expected: PASS

- [ ] **Step 5: Commit**

```bash
git add src/api/routes/rule_instances.py src/api/app.py tests/api/test_rule_instances.py
git commit -m "feat: add rule instances API endpoints"
```

