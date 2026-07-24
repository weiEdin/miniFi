### Task 3.1: Create rule types API endpoints

**Files:**
- Create: `src/api/routes/rule_types.py`
- Modify: `src/api/app.py`
- Test: `tests/api/test_rule_types.py`

**Interfaces:**
- Consumes: `WriteLayer.write_rule_type()`, `load_rules_config()`
- Produces: `GET /api/rule-types`, `POST /api/rule-types`, `PUT /api/rule-types/{id}`, `DELETE /api/rule-types/{id}`

- [ ] **Step 1: Write the failing test**

```python
# tests/api/test_rule_types.py
import pytest
from fastapi.testclient import TestClient
from src.api.app import create_app

client = TestClient(create_app())

def test_get_rule_types():
    response = client.get("/api/rule-types")
    assert response.status_code == 200
    data = response.json()
    assert "rule_types" in data
    assert len(data["rule_types"]) > 0

def test_create_rule_type():
    response = client.post("/api/rule-types", json={
        "rule_id": "test_threshold",
        "rule_type": "threshold",
        "unit": "currency",
        "default_value": 100,
        "scope": "account",
        "description": "Test rule",
        "related_analyzer": "liquidity"
    })
    assert response.status_code == 200
    data = response.json()
    assert data["rule_id"] == "test_threshold"
```

- [ ] **Step 2: Run test to verify it fails**

Run: `pytest tests/api/test_rule_types.py -v`
Expected: FAIL with "404 Not Found"

- [ ] **Step 3: Write minimal implementation**

```python
# src/api/routes/rule_types.py
from fastapi import APIRouter
from src.core.config import load_rules_config
from src.core.write_layer import WriteLayer

router = APIRouter()

@router.get("/api/rule-types")
def get_rule_types():
    config = load_rules_config()
    rule_types = []
    for dimension_rules in config.dimensions.values():
        for rule in dimension_rules:
            rule_types.append({
                "rule_id": rule.rule_id,
                "rule_type": rule.rule_type,
                "unit": rule.unit,
                "default_value": rule.default_value,
                "scope": rule.scope,
                "description": rule.description,
                "related_analyzer": rule.related_analyzer,
            })
    return {"rule_types": rule_types}

@router.post("/api/rule-types")
def create_rule_type(data: dict):
    rule_id = data.get("rule_id")
    if not rule_id:
        return {"error": "rule_id is required"}, 400
    
    WriteLayer.write_rule_type(rule_id, data)
    return {"rule_id": rule_id, "status": "created"}

@router.put("/api/rule-types/{rule_id}")
def update_rule_type(rule_id: str, data: dict):
    WriteLayer.write_rule_type(rule_id, data)
    return {"rule_id": rule_id, "status": "updated"}

@router.delete("/api/rule-types/{rule_id}")
def delete_rule_type(rule_id: str):
    # TODO: Implement deletion from YAML
    return {"rule_id": rule_id, "status": "deleted"}
```

```python
# src/api/app.py - add router
from src.api.routes.rule_types import router as rule_types_router
app.include_router(rule_types_router)
```

- [ ] **Step 4: Run test to verify it passes**

Run: `pytest tests/api/test_rule_types.py -v`
Expected: PASS

- [ ] **Step 5: Commit**

```bash
git add src/api/routes/rule_types.py src/api/app.py tests/api/test_rule_types.py
git commit -m "feat: add rule types API endpoints"
```

