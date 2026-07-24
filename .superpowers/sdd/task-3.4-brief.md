### Task 3.4: Create account assets and snapshots endpoints

**Files:**
- Modify: `src/api/routes/accounts.py`
- Test: `tests/api/test_account_assets.py`

**Interfaces:**
- Consumes: `get_session()`, `Asset`, `AssetSnapshot` models
- Produces: `GET /api/accounts/{id}/assets`, `GET /api/accounts/{id}/snapshots`

- [ ] **Step 1: Write the failing test**

```python
# tests/api/test_account_assets.py
import pytest
from fastapi.testclient import TestClient
from src.api.app import create_app

client = TestClient(create_app())

def test_get_account_assets():
    response = client.get("/api/accounts/acct_barclays/assets")
    assert response.status_code == 200
    data = response.json()
    assert "assets" in data

def test_get_account_snapshots():
    response = client.get("/api/accounts/acct_barclays/snapshots")
    assert response.status_code == 200
    data = response.json()
    assert "snapshots" in data
```

- [ ] **Step 2: Run test to verify it fails**

Run: `pytest tests/api/test_account_assets.py -v`
Expected: FAIL with "404 Not Found"

- [ ] **Step 3: Write minimal implementation**

```python
# src/api/routes/accounts.py - add these endpoints
@router.get("/api/accounts/{account_id}/assets")
def get_account_assets(account_id: str):
    with get_session() as session:
        from src.core.models import Asset
        assets = session.query(Asset).filter(Asset.account_id == account_id).all()
        result = []
        for asset in assets:
            result.append({
                "id": asset.id,
                "name": asset.name,
                "asset_type": asset.asset_type,
                "market_value": asset.market_value,
                "currency": asset.currency,
                "last_updated": asset.last_updated,
            })
    return {"assets": result}

@router.get("/api/accounts/{account_id}/snapshots")
def get_account_snapshots(account_id: str, days: int = 30):
    with get_session() as session:
        from src.core.models import Asset, AssetSnapshot
        from datetime import datetime, timedelta
        
        # Get asset IDs for this account
        asset_ids = [
            a.id for a in 
            session.query(Asset).filter(Asset.account_id == account_id).all()
        ]
        
        # Get snapshots for these assets
        cutoff_date = (datetime.now() - timedelta(days=days)).strftime("%Y-%m-%d")
        snapshots = session.query(AssetSnapshot).filter(
            AssetSnapshot.asset_id.in_(asset_ids),
            AssetSnapshot.date >= cutoff_date
        ).order_by(AssetSnapshot.date).all()
        
        result = []
        for snap in snapshots:
            result.append({
                "asset_id": snap.asset_id,
                "date": snap.date,
                "market_value": snap.market_value,
                "currency": snap.currency,
            })
    return {"snapshots": result}
```

- [ ] **Step 4: Run test to verify it passes**

Run: `pytest tests/api/test_account_assets.py -v`
Expected: PASS

- [ ] **Step 5: Commit**

```bash
git add src/api/routes/accounts.py tests/api/test_account_assets.py
git commit -m "feat: add account assets and snapshots endpoints"
```

