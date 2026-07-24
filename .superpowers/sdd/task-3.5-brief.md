### Task 3.5: Create assets CRUD endpoints

**Files:**
- Modify: `src/api/routes/assets.py`
- Test: `tests/api/test_assets_crud.py`

**Interfaces:**
- Consumes: `get_session()`, `Asset` model, `WriteLayer`
- Produces: `POST /api/assets`, `PUT /api/assets/{id}`, `DELETE /api/assets/{id}`

- [ ] **Step 1: Write the failing test**

```python
# tests/api/test_assets_crud.py
import pytest
from fastapi.testclient import TestClient
from src.api.app import create_app

client = TestClient(create_app())

def test_create_asset():
    response = client.post("/api/assets", json={
        "account_id": "acct_barclays",
        "asset_type": "cash",
        "name": "Test Cash",
        "currency": "GBP",
        "market_value": 1000
    })
    assert response.status_code == 200
    data = response.json()
    assert data["status"] == "created"

def test_update_asset():
    # First create an asset
    client.post("/api/assets", json={
        "account_id": "acct_barclays",
        "asset_type": "cash",
        "name": "Update Test",
        "currency": "GBP",
        "market_value": 500
    })
    
    response = client.put("/api/assets/acct_barclays_cash_Update Test", json={
        "market_value": 750
    })
    assert response.status_code == 200
    data = response.json()
    assert data["status"] == "updated"
```

- [ ] **Step 2: Run test to verify it fails**

Run: `pytest tests/api/test_assets_crud.py -v`
Expected: FAIL with "Method Not Allowed" or "404"

- [ ] **Step 3: Write minimal implementation**

```python
# src/api/routes/assets.py - add these endpoints
@router.post("/api/assets")
def create_asset(data: dict):
    from src.core.write_layer import WriteLayer
    
    asset_id = WriteLayer.write_asset_snapshot(
        account_id=data["account_id"],
        asset_type=data["asset_type"],
        name=data["name"],
        currency=data["currency"],
        value=data["market_value"],
        confidence=data.get("confidence", "high"),
        source_file=data.get("source_file")
    )
    return {"status": "created", "asset_id": asset_id}

@router.put("/api/assets/{asset_id}")
def update_asset(asset_id: str, data: dict):
    from src.core.write_layer import WriteLayer
    from src.core.db import get_session
    from src.core.models import Asset
    
    # Parse asset_id to get components
    # asset_id format: "{account_id}_{asset_type}_{name}"
    parts = asset_id.split("_", 2)
    if len(parts) < 3:
        return {"error": "Invalid asset_id format"}, 400
    
    account_id = parts[0]
    asset_type = parts[1]
    name = "_".join(parts[2:])
    
    # Update the asset
    with get_session() as session:
        asset = session.query(Asset).filter(Asset.id == asset_id).first()
        if asset:
            if "market_value" in data:
                asset.market_value = data["market_value"]
            if "confidence" in data:
                asset.confidence = data["confidence"]
            asset.last_updated = __import__("datetime").datetime.now().strftime("%Y-%m-%d")
    
    return {"status": "updated", "asset_id": asset_id}

@router.delete("/api/assets/{asset_id}")
def delete_asset(asset_id: str):
    from src.core.db import get_session
    from src.core.models import Asset
    
    with get_session() as session:
        asset = session.query(Asset).filter(Asset.id == asset_id).first()
        if asset:
            session.delete(asset)
    
    return {"status": "deleted", "asset_id": asset_id}
```

- [ ] **Step 4: Run test to verify it passes**

Run: `pytest tests/api/test_assets_crud.py -v`
Expected: PASS

- [ ] **Step 5: Commit**

```bash
git add src/api/routes/assets.py tests/api/test_assets_crud.py
git commit -m "feat: add assets CRUD endpoints"
```

