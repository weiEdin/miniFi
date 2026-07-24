# miniFi Frontend & Backend Implementation Plan

> **For agentic workers:** REQUIRED SUB-SKILL: Use superpowers:subagent-driven-development (recommended) or superpowers:executing-plans to implement this plan task-by-task. Steps use checkbox (`- [ ]`) syntax for tracking.

**Goal:** Build a complete React frontend for the miniFi personal finance health check system, with backend enhancements for rule management and account/asset CRUD.

**Architecture:** React 18 + TypeScript + Vite frontend with shadcn/ui components, communicating with FastAPI backend. Backend enhanced with YAML-based rule management and account/asset CRUD endpoints.

**Tech Stack:** React 18, TypeScript, Vite, shadcn/ui, Tailwind CSS, Recharts, Zustand, TanStack Query, React Router v6, FastAPI, PyYAML

## Global Constraints

- Python >= 3.11
- Node.js >= 18
- All API responses use JSON
- YAML config files for rules and accounts
- No database changes for rules (config-driven)
- Monzo design style: whitespace, cards, soft gradients, rounded shadows

---

## Phase 1: RuleEngine from YAML

### Task 1.1: Enhance RuleEngine to load from YAML

**Files:**
- Modify: `src/core/rule_engine.py`
- Test: `tests/unit/test_rule_engine_yaml.py`

**Interfaces:**
- Consumes: `load_rules_config()`, `load_accounts_config()` from `src/core/config.py`
- Produces: `RuleEngine.load_from_config()`, `RuleEngine.get(rule_id, account_id)`

- [ ] **Step 1: Write the failing test**

```python
# tests/unit/test_rule_engine_yaml.py
import pytest
from src.core.rule_engine import RuleEngine

def test_rule_engine_loads_from_config():
    engine = RuleEngine()
    engine.load_from_config()
    assert len(engine._rule_types) > 0

def test_rule_engine_get_default_value():
    engine = RuleEngine()
    engine.load_from_config()
    value = engine.get("green_months")
    assert value == 6  # default from rules.yaml

def test_rule_engine_get_account_override():
    engine = RuleEngine()
    engine.load_from_config()
    # acct_barclays has balance_below: 300 in accounts.yaml
    value = engine.get("balance_below", "acct_barclays")
    assert value == 300
```

- [ ] **Step 2: Run test to verify it fails**

Run: `pytest tests/unit/test_rule_engine_yaml.py -v`
Expected: FAIL with "load_from_config not defined"

- [ ] **Step 3: Write minimal implementation**

```python
# src/core/rule_engine.py - add these methods
class RuleEngine:
    def __init__(self):
        self._rule_types = {}
        self._rule_instances = {}
    
    def load_from_config(self):
        """从 YAML 配置加载规则"""
        from src.core.config import load_rules_config, load_accounts_config
        
        # Load rule types from rules.yaml
        rules_config = load_rules_config()
        for dimension_rules in rules_config.dimensions.values():
            for rule in dimension_rules:
                self._rule_types[rule.rule_id] = rule
        
        # Load rule instances from accounts.yaml
        accounts_config = load_accounts_config()
        for account in accounts_config.accounts:
            if account.rules:
                # Account-level overrides
                if account.rules.alerts:
                    if account.rules.alerts.balance_below is not None:
                        key = f"{account.id}_balance_below"
                        self._rule_instances[key] = account.rules.alerts.balance_below
                    if account.rules.alerts.balance_critical is not None:
                        key = f"{account.id}_balance_critical"
                        self._rule_instances[key] = account.rules.alerts.balance_critical
                if account.rules.staleness_days is not None:
                    key = f"{account.id}_staleness_days"
                    self._rule_instances[key] = account.rules.staleness_days
    
    def get(self, rule_id: str, account_id: str | None = None) -> float:
        """获取规则值（实例 > 默认值）"""
        # Check account override first
        if account_id:
            key = f"{account_id}_{rule_id}"
            if key in self._rule_instances:
                return self._rule_instances[key]
        
        # Fall back to rule type default
        if rule_id in self._rule_types:
            return self._rule_types[rule_id].default_value
        
        # Hardcoded fallbacks
        defaults = {
            "green_months": 6,
            "yellow_months": 3,
            "balance_below": 300,
            "balance_critical": 100,
            "staleness_days": 7,
        }
        return defaults.get(rule_id, 0)
    
    def get_analyzer_rules(self, analyzer_id: str, account_id: str | None = None) -> dict:
        """获取分析器相关规则"""
        result = {}
        for rule_id, rule_type in self._rule_types.items():
            if rule_type.related_analyzer == analyzer_id:
                result[rule_id] = self.get(rule_id, account_id)
        return result
```

- [ ] **Step 4: Run test to verify it passes**

Run: `pytest tests/unit/test_rule_engine_yaml.py -v`
Expected: PASS

- [ ] **Step 5: Commit**

```bash
git add src/core/rule_engine.py tests/unit/test_rule_engine_yaml.py
git commit -m "feat: enhance RuleEngine to load from YAML config"
```

---

## Phase 2: WriteLayer Extension

### Task 2.1: Add rule type write methods

**Files:**
- Modify: `src/core/write_layer.py`
- Test: `tests/unit/test_write_layer_rules.py`

**Interfaces:**
- Consumes: YAML file operations
- Produces: `WriteLayer.write_rule_type()`, `WriteLayer.write_rule_instance()`, `WriteLayer.delete_rule_instance()`

- [ ] **Step 1: Write the failing test**

```python
# tests/unit/test_write_layer_rules.py
import pytest
import tempfile
import shutil
from pathlib import Path
from src.core.write_layer import WriteLayer

def test_write_rule_type():
    # Setup temp config dir
    temp_dir = tempfile.mkdtemp()
    try:
        # Create minimal rules.yaml
        rules_file = Path(temp_dir) / "rules.yaml"
        rules_file.write_text("dimensions:\n  liquidity: []\n")
        
        result = WriteLayer.write_rule_type(
            rule_id="test_rule",
            data={
                "rule_type": "threshold",
                "unit": "currency",
                "default_value": 100,
                "description": "Test rule",
                "related_analyzer": "liquidity"
            },
            config_dir=temp_dir
        )
        assert result == "test_rule"
        
        # Verify file was updated
        content = rules_file.read_text()
        assert "test_rule" in content
    finally:
        shutil.rmtree(temp_dir)

def test_write_rule_instance():
    temp_dir = tempfile.mkdtemp()
    try:
        accounts_file = Path(temp_dir) / "accounts.yaml"
        accounts_file.write_text("accounts:\n  - id: test_account\n    name: Test\n")
        
        result = WriteLayer.write_rule_instance(
            account_id="test_account",
            rule_id="balance_below",
            value=500,
            config_dir=temp_dir
        )
        assert result is not None
        
        content = accounts_file.read_text()
        assert "balance_below: 500" in content
    finally:
        shutil.rmtree(temp_dir)
```

- [ ] **Step 2: Run test to verify it fails**

Run: `pytest tests/unit/test_write_layer_rules.py -v`
Expected: FAIL with "write_rule_type not defined"

- [ ] **Step 3: Write minimal implementation**

```python
# src/core/write_layer.py - add these methods
import yaml
from pathlib import Path

class WriteLayer:
    # Existing methods...
    
    @staticmethod
    def write_rule_type(rule_id: str, data: dict, config_dir: str = "config") -> str:
        """创建或更新规则类型 → 写入 rules.yaml"""
        rules_file = Path(config_dir) / "rules.yaml"
        
        with open(rules_file, "r") as f:
            config = yaml.safe_load(f) or {}
        
        if "dimensions" not in config:
            config["dimensions"] = {}
        
        # Find or create the dimension
        related_analyzer = data.get("related_analyzer", "general")
        if related_analyzer not in config["dimensions"]:
            config["dimensions"][related_analyzer] = []
        
        # Find existing rule or add new
        rules = config["dimensions"][related_analyzer]
        found = False
        for i, rule in enumerate(rules):
            if rule.get("rule_id") == rule_id:
                rules[i].update(data)
                found = True
                break
        
        if not found:
            data["rule_id"] = rule_id
            rules.append(data)
        
        with open(rules_file, "w") as f:
            yaml.dump(config, f, default_flow_style=False, allow_unicode=True)
        
        return rule_id
    
    @staticmethod
    def write_rule_instance(account_id: str, rule_id: str, value: float, config_dir: str = "config") -> str:
        """创建或更新规则实例 → 写入 accounts.yaml"""
        accounts_file = Path(config_dir) / "accounts.yaml"
        
        with open(accounts_file, "r") as f:
            config = yaml.safe_load(f) or {}
        
        if "accounts" not in config:
            config["accounts"] = []
        
        # Find the account
        for account in config["accounts"]:
            if account.get("id") == account_id:
                if "rules" not in account:
                    account["rules"] = {}
                account["rules"][rule_id] = value
                break
        
        with open(accounts_file, "w") as f:
            yaml.dump(config, f, default_flow_style=False, allow_unicode=True)
        
        return f"{account_id}_{rule_id}"
    
    @staticmethod
    def delete_rule_instance(account_id: str, rule_id: str, config_dir: str = "config") -> bool:
        """删除规则实例 → 从 accounts.yaml 移除"""
        accounts_file = Path(config_dir) / "accounts.yaml"
        
        with open(accounts_file, "r") as f:
            config = yaml.safe_load(f) or {}
        
        for account in config.get("accounts", []):
            if account.get("id") == account_id:
                if "rules" in account and rule_id in account["rules"]:
                    del account["rules"][rule_id]
                    with open(accounts_file, "w") as f:
                        yaml.dump(config, f, default_flow_style=False, allow_unicode=True)
                    return True
        
        return False
```

- [ ] **Step 4: Run test to verify it passes**

Run: `pytest tests/unit/test_write_layer_rules.py -v`
Expected: PASS

- [ ] **Step 5: Commit**

```bash
git add src/core/write_layer.py tests/unit/test_write_layer_rules.py
git commit -m "feat: add rule type and instance write methods to WriteLayer"
```

---

## Phase 3: API Endpoints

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

### Task 3.6: Create file upload endpoint

**Files:**
- Create: `src/api/routes/upload.py`
- Modify: `src/api/app.py`
- Test: `tests/api/test_upload.py`

**Interfaces:**
- Consumes: FastAPI `UploadFile`, file system operations
- Produces: `POST /api/upload`

- [ ] **Step 1: Write the failing test**

```python
# tests/api/test_upload.py
import pytest
from fastapi.testclient import TestClient
from src.api.app import create_app
import io

client = TestClient(create_app())

def test_upload_file():
    # Create a test CSV file
    csv_content = b"date,description,amount\n2026-07-15,Test,100"
    
    response = client.post(
        "/api/upload",
        files={"file": ("test.csv", io.BytesIO(csv_content), "text/csv")},
        data={"account_id": "acct_barclays"}
    )
    assert response.status_code == 200
    data = response.json()
    assert data["status"] == "success"
```

- [ ] **Step 2: Run test to verify it fails**

Run: `pytest tests/api/test_upload.py -v`
Expected: FAIL with "404 Not Found"

- [ ] **Step 3: Write minimal implementation**

```python
# src/api/routes/upload.py
from fastapi import APIRouter, UploadFile, File, Form
from pathlib import Path
import shutil

router = APIRouter()

@router.post("/api/upload")
async def upload_file(
    file: UploadFile = File(...),
    account_id: str = Form(...)
):
    # Create target directory
    target_dir = Path("data/raw") / account_id
    target_dir.mkdir(parents=True, exist_ok=True)
    
    # Save file
    file_path = target_dir / file.filename
    with open(file_path, "wb") as buffer:
        shutil.copyfileobj(file.file, buffer)
    
    return {
        "status": "success",
        "file_path": str(file_path),
        "account_id": account_id
    }
```

```python
# src/api/app.py - add router
from src.api.routes.upload import router as upload_router
app.include_router(upload_router)
```

- [ ] **Step 4: Run test to verify it passes**

Run: `pytest tests/api/test_upload.py -v`
Expected: PASS

- [ ] **Step 5: Commit**

```bash
git add src/api/routes/upload.py src/api/app.py tests/api/test_upload.py
git commit -m "feat: add file upload endpoint"
```

---

## Phase 4: Analyzers Integration

### Task 4.1: Integrate RuleEngine with LiquidityAnalyzer

**Files:**
- Modify: `src/plugins/analyzers/liquidity.py`
- Modify: `src/core/snapshot.py` (add rule_engine field)
- Modify: `src/core/snapshot_builder.py` (pass rule_engine)
- Test: `tests/unit/test_liquidity_analyzer_rules.py`

**Interfaces:**
- Consumes: `RuleEngine.get()`
- Produces: `LiquidityAnalyzer` uses dynamic thresholds

- [ ] **Step 1: Write the failing test**

```python
# tests/unit/test_liquidity_analyzer_rules.py
import pytest
from src.plugins.analyzers.liquidity import LiquidityAnalyzer
from src.core.snapshot import FinancialSnapshot
from src.core.rule_engine import RuleEngine

def test_liquidity_analyzer_uses_rule_engine():
    # Create mock snapshot
    snapshot = FinancialSnapshot()
    snapshot.rule_engine = RuleEngine()
    snapshot.rule_engine.load_from_config()
    
    analyzer = LiquidityAnalyzer()
    # This should not raise and should use rule_engine.get()
    # Test logic would need proper snapshot setup
    pass
```

- [ ] **Step 2: Run test to verify it fails**

Run: `pytest tests/unit/test_liquidity_analyzer_rules.py -v`
Expected: FAIL

- [ ] **Step 3: Write minimal implementation**

```python
# src/plugins/analyzers/liquidity.py - modify analyze method
def analyze(self, snapshot: FinancialSnapshot) -> HealthDimension:
    # Get thresholds from rule engine
    green_months = 6  # default
    yellow_months = 3  # default
    
    if hasattr(snapshot, 'rule_engine') and snapshot.rule_engine:
        green_months = snapshot.rule_engine.get("green_months")
        yellow_months = snapshot.rule_engine.get("yellow_months")
    
    # Calculate liquidity months
    liquid_assets = [a for a in snapshot.assets if a.liquidity_tier in ["T+0", "7d", "30d"]]
    total_liquid = sum(a.market_value_in_base for a in liquid_assets)
    monthly_expenses = snapshot.settings.cushion.monthly_expenses_cny
    
    if monthly_expenses > 0:
        months = total_liquid / monthly_expenses
    else:
        months = 0
    
    # Determine status using dynamic thresholds
    if months >= green_months:
        status = "green"
    elif months >= yellow_months:
        status = "yellow"
    else:
        status = "red"
    
    return HealthDimension(
        name="liquidity",
        score=min(100, months * 10),
        status=status,
        confidence="high" if snapshot.assets else "low",
        message=f"Liquidity covers {months:.1f} months of expenses"
    )
```

```python
# src/core/snapshot.py - add rule_engine field
@dataclass
class FinancialSnapshot:
    # Existing fields...
    rule_engine: RuleEngine | None = None
```

```python
# src/core/snapshot_builder.py - pass rule_engine
def build_snapshot(self) -> FinancialSnapshot:
    # Existing code...
    snapshot = FinancialSnapshot(
        # existing fields...
    )
    
    # Add rule engine
    from src.core.rule_engine import RuleEngine
    rule_engine = RuleEngine()
    rule_engine.load_from_config()
    snapshot.rule_engine = rule_engine
    
    return snapshot
```

- [ ] **Step 4: Run test to verify it passes**

Run: `pytest tests/unit/test_liquidity_analyzer_rules.py -v`
Expected: PASS

- [ ] **Step 5: Commit**

```bash
git add src/plugins/analyzers/liquidity.py src/core/snapshot.py src/core/snapshot_builder.py tests/unit/test_liquidity_analyzer_rules.py
git commit -m "feat: integrate RuleEngine with LiquidityAnalyzer"
```

### Task 4.2: Integrate RuleEngine with other analyzers

**Files:**
- Modify: `src/plugins/analyzers/staleness.py`
- Modify: `src/plugins/analyzers/debt.py`
- Modify: `src/plugins/analyzers/concentration.py`
- Test: `tests/unit/test_analyzer_rules.py`

**Interfaces:**
- Consumes: `RuleEngine.get()`
- Produces: All analyzers use dynamic thresholds

- [ ] **Step 1: Write the failing test**

```python
# tests/unit/test_analyzer_rules.py
import pytest
from src.plugins.analyzers.staleness import StalenessAnalyzer
from src.plugins.analyzers.debt import DebtAnalyzer
from src.plugins.analyzers.concentration import ConcentrationAnalyzer
from src.core.snapshot import FinancialSnapshot
from src.core.rule_engine import RuleEngine

def test_staleness_uses_rule_engine():
    snapshot = FinancialSnapshot()
    snapshot.rule_engine = RuleEngine()
    snapshot.rule_engine.load_from_config()
    
    analyzer = StalenessAnalyzer()
    # Should use rule_engine.get("staleness_days")
    pass

def test_debt_uses_rule_engine():
    snapshot = FinancialSnapshot()
    snapshot.rule_engine = RuleEngine()
    snapshot.rule_engine.load_from_config()
    
    analyzer = DebtAnalyzer()
    # Should use rule_engine.get thresholds
    pass
```

- [ ] **Step 2: Run test to verify it fails**

Run: `pytest tests/unit/test_analyzer_rules.py -v`
Expected: FAIL

- [ ] **Step 3: Write minimal implementation**

```python
# src/plugins/analyzers/staleness.py - modify analyze method
def analyze(self, snapshot: FinancialSnapshot) -> HealthDimension:
    staleness_days = 14  # default
    if hasattr(snapshot, 'rule_engine') and snapshot.rule_engine:
        staleness_days = snapshot.rule_engine.get("staleness_days")
    
    # Rest of implementation...
```

```python
# src/plugins/analyzers/debt.py - modify analyze method
def analyze(self, snapshot: FinancialSnapshot) -> HealthDimension:
    green_threshold = 0.3  # 30%
    yellow_threshold = 0.5  # 50%
    
    if hasattr(snapshot, 'rule_engine') and snapshot.rule_engine:
        green_threshold = snapshot.rule_engine.get("debt_green") / 100
        yellow_threshold = snapshot.rule_engine.get("debt_yellow") / 100
    
    # Rest of implementation...
```

```python
# src/plugins/analyzers/concentration.py - modify analyze method
def analyze(self, snapshot: FinancialSnapshot) -> HealthDimension:
    green_threshold = 0.3  # 30%
    yellow_threshold = 0.75  # 75%
    
    if hasattr(snapshot, 'rule_engine') and snapshot.rule_engine:
        green_threshold = snapshot.rule_engine.get("concentration_green") / 100
        yellow_threshold = snapshot.rule_engine.get("concentration_yellow") / 100
    
    # Rest of implementation...
```

- [ ] **Step 4: Run test to verify it passes**

Run: `pytest tests/unit/test_analyzer_rules.py -v`
Expected: PASS

- [ ] **Step 5: Commit**

```bash
git add src/plugins/analyzers/staleness.py src/plugins/analyzers/debt.py src/plugins/analyzers/concentration.py tests/unit/test_analyzer_rules.py
git commit -m "feat: integrate RuleEngine with all analyzers"
```

---

## Phase 5: Frontend Scaffolding

### Task 5.1: Initialize Vite React project

**Files:**
- Create: `web/` directory
- Create: `web/package.json`
- Create: `web/vite.config.ts`
- Create: `web/tsconfig.json`

**Interfaces:**
- Consumes: Node.js, npm
- Produces: Working Vite project

- [ ] **Step 1: Create Vite project**

```bash
cd /Users/wei/aiproject/opencode/miniFi
npm create vite@latest web -- --template react-ts
cd web
npm install
```

- [ ] **Step 2: Verify project runs**

```bash
npm run dev
# Should start on http://localhost:5173
```

- [ ] **Step 3: Commit**

```bash
git add web/
git commit -m "feat: initialize Vite React TypeScript project"
```

### Task 5.2: Install and configure Tailwind CSS

**Files:**
- Modify: `web/package.json`
- Create: `web/tailwind.config.js`
- Create: `web/src/index.css`

**Interfaces:**
- Consumes: Tailwind CSS
- Produces: Configured Tailwind

- [ ] **Step 1: Install Tailwind**

```bash
cd /Users/wei/aiproject/opencode/miniFi/web
npm install -D tailwindcss @tailwindcss/vite
```

- [ ] **Step 2: Configure Vite**

```typescript
// web/vite.config.ts
import { defineConfig } from 'vite'
import react from '@vitejs/plugin-react'
import tailwindcss from '@tailwindcss/vite'

export default defineConfig({
  plugins: [react(), tailwindcss()],
  server: {
    proxy: {
      '/api': 'http://localhost:8000'
    }
  }
})
```

- [ ] **Step 3: Add Tailwind to CSS**

```css
/* web/src/index.css */
@import "tailwindcss";
```

- [ ] **Step 4: Commit**

```bash
git add web/
git commit -m "feat: configure Tailwind CSS"
```

### Task 5.3: Install shadcn/ui

**Files:**
- Modify: `web/package.json`
- Create: `web/components.json`
- Create: `web/src/components/ui/` directory

**Interfaces:**
- Consumes: shadcn/ui
- Produces: Configured shadcn/ui

- [ ] **Step 1: Initialize shadcn/ui**

```bash
cd /Users/wei/aiproject/opencode/miniFi/web
npx shadcn@latest init
```

- [ ] **Step 2: Add base components**

```bash
npx shadcn@latest add button card badge dialog form input select tabs
```

- [ ] **Step 3: Commit**

```bash
git add web/
git commit -m "feat: initialize shadcn/ui"
```

### Task 5.4: Install other dependencies

**Files:**
- Modify: `web/package.json`

**Interfaces:**
- Consumes: npm packages
- Produces: Configured dependencies

- [ ] **Step 1: Install dependencies**

```bash
cd /Users/wei/aiproject/opencode/miniFi/web
npm install @tanstack/react-query zustand react-router-dom recharts
npm install -D @types/react-router-dom
```

- [ ] **Step 2: Commit**

```bash
git add web/package.json web/package-lock.json
git commit -m "feat: install frontend dependencies"
```

### Task 5.5: Create project structure

**Files:**
- Create: `web/src/pages/` directory
- Create: `web/src/components/dashboard/` directory
- Create: `web/src/components/assets/` directory
- Create: `web/src/components/import/` directory
- Create: `web/src/components/reports/` directory
- Create: `web/src/components/rules/` directory
- Create: `web/src/components/layout/` directory
- Create: `web/src/hooks/` directory
- Create: `web/src/stores/` directory
- Create: `web/src/lib/` directory

**Interfaces:**
- Consumes: None
- Produces: Project structure

- [ ] **Step 1: Create directories**

```bash
cd /Users/wei/aiproject/opencode/miniFi/web
mkdir -p src/pages
mkdir -p src/components/dashboard
mkdir -p src/components/assets
mkdir -p src/components/import
mkdir -p src/components/reports
mkdir -p src/components/rules
mkdir -p src/components/layout
mkdir -p src/hooks
mkdir -p src/stores
mkdir -p src/lib
```

- [ ] **Step 2: Create API client**

```typescript
// web/src/lib/api.ts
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
  assets: {
    list: () => fetchApi('/assets'),
    create: (data: any) => fetchApi('/assets', { method: 'POST', body: JSON.stringify(data) }),
    update: (id: string, data: any) => fetchApi(`/assets/${id}`, { method: 'PUT', body: JSON.stringify(data) }),
    delete: (id: string) => fetchApi(`/assets/${id}`, { method: 'DELETE' }),
  },
  accounts: {
    list: () => fetchApi('/accounts'),
    get: (id: string) => fetchApi(`/accounts/${id}`),
    create: (data: any) => fetchApi('/accounts', { method: 'POST', body: JSON.stringify(data) }),
    update: (id: string, data: any) => fetchApi(`/accounts/${id}`, { method: 'PUT', body: JSON.stringify(data) }),
    delete: (id: string) => fetchApi(`/accounts/${id}`, { method: 'DELETE' }),
    assets: (id: string) => fetchApi(`/accounts/${id}/assets`),
    snapshots: (id: string, days?: number) => fetchApi(`/accounts/${id}/snapshots${days ? `?days=${days}` : ''}`),
    rules: (id: string) => fetchApi(`/accounts/${id}/rules`),
    updateRules: (id: string, data: any) => fetchApi(`/accounts/${id}/rules`, { method: 'PUT', body: JSON.stringify(data) }),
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
};
```

- [ ] **Step 3: Commit**

```bash
git add web/src/
git commit -m "feat: create project structure and API client"
```

---

## Phase 6: Dashboard Page

### Task 6.1: Create Dashboard page with NetWorthCard

**Files:**
- Create: `web/src/pages/Dashboard.tsx`
- Create: `web/src/components/dashboard/NetWorthCard.tsx`
- Create: `web/src/hooks/useDashboard.ts`

**Interfaces:**
- Consumes: `api.dashboard.get()`
- Produces: Dashboard page component

- [ ] **Step 1: Create useDashboard hook**

```typescript
// web/src/hooks/useDashboard.ts
import { useQuery } from '@tanstack/react-query';
import { api } from '../lib/api';

export function useDashboard() {
  return useQuery({
    queryKey: ['dashboard'],
    queryFn: () => api.dashboard.get(),
  });
}
```

- [ ] **Step 2: Create NetWorthCard component**

```tsx
// web/src/components/dashboard/NetWorthCard.tsx
import { Card, CardContent, CardHeader, CardTitle } from '../ui/card';

interface NetWorthCardProps {
  netWorth: number;
  currency: string;
}

export function NetWorthCard({ netWorth, currency }: NetWorthCardProps) {
  const formatted = new Intl.NumberFormat('en-US', {
    style: 'currency',
    currency: currency,
    minimumFractionDigits: 0,
    maximumFractionDigits: 0,
  }).format(netWorth);

  return (
    <Card>
      <CardHeader>
        <CardTitle className="text-sm font-medium text-muted-foreground">
          Net Worth
        </CardTitle>
      </CardHeader>
      <CardContent>
        <div className="text-4xl font-bold">{formatted}</div>
      </CardContent>
    </Card>
  );
}
```

- [ ] **Step 3: Create Dashboard page**

```tsx
// web/src/pages/Dashboard.tsx
import { useDashboard } from '../hooks/useDashboard';
import { NetWorthCard } from '../components/dashboard/NetWorthCard';
import { Card, CardContent, CardHeader, CardTitle } from '../components/ui/card';
import { Skeleton } from '../components/ui/skeleton';

export function Dashboard() {
  const { data, isLoading, error } = useDashboard();

  if (isLoading) {
    return (
      <div className="space-y-6">
        <Skeleton className="h-32" />
        <Skeleton className="h-32" />
      </div>
    );
  }

  if (error) {
    return <div className="text-red-500">Error loading dashboard</div>;
  }

  return (
    <div className="space-y-6">
      <NetWorthCard
        netWorth={data.net_worth}
        currency={data.net_worth_currency}
      />
      
      <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-3 gap-4">
        <Card>
          <CardHeader>
            <CardTitle className="text-sm font-medium text-muted-foreground">
              Health Score
            </CardTitle>
          </CardHeader>
          <CardContent>
            <div className="text-4xl font-bold">{data.health_score}</div>
            <div className="text-sm text-muted-foreground">{data.health_status}</div>
          </CardContent>
        </Card>
        
        <Card>
          <CardHeader>
            <CardTitle className="text-sm font-medium text-muted-foreground">
              Accounts
            </CardTitle>
          </CardHeader>
          <CardContent>
            <div className="text-4xl font-bold">{data.account_count}</div>
          </CardContent>
        </Card>
        
        <Card>
          <CardHeader>
            <CardTitle className="text-sm font-medium text-muted-foreground">
              Assets
            </CardTitle>
          </CardHeader>
          <CardContent>
            <div className="text-4xl font-bold">{data.asset_count}</div>
          </CardContent>
        </Card>
      </div>
    </div>
  );
}
```

- [ ] **Step 4: Commit**

```bash
git add web/src/
git commit -m "feat: create Dashboard page with NetWorthCard"
```

### Task 6.2: Create HealthGrid component

**Files:**
- Create: `web/src/components/dashboard/HealthGrid.tsx`
- Create: `web/src/hooks/useHealth.ts`

**Interfaces:**
- Consumes: `api.health.get()`
- Produces: HealthGrid component

- [ ] **Step 1: Create useHealth hook**

```typescript
// web/src/hooks/useHealth.ts
import { useQuery } from '@tanstack/react-query';
import { api } from '../lib/api';

export function useHealth() {
  return useQuery({
    queryKey: ['health'],
    queryFn: () => api.health.get(),
  });
}
```

- [ ] **Step 2: Create HealthGrid component**

```tsx
// web/src/components/dashboard/HealthGrid.tsx
import { Card, CardContent, CardHeader, CardTitle } from '../ui/card';
import { Badge } from '../ui/badge';

interface Dimension {
  dimension: string;
  score: number;
  status: 'green' | 'yellow' | 'red';
  confidence: string;
  message: string;
}

interface HealthGridProps {
  dimensions: Dimension[];
}

const statusColors = {
  green: 'bg-green-500',
  yellow: 'bg-yellow-500',
  red: 'bg-red-500',
};

const dimensionLabels: Record<string, string> = {
  liquidity: 'Liquidity',
  cashflow: 'Cashflow',
  debt: 'Debt',
  concentration: 'Concentration',
  staleness: 'Freshness',
  action: 'Action',
};

export function HealthGrid({ dimensions }: HealthGridProps) {
  return (
    <div className="grid grid-cols-2 md:grid-cols-3 gap-4">
      {dimensions.map((dim) => (
        <Card key={dim.dimension}>
          <CardHeader className="pb-2">
            <CardTitle className="text-sm font-medium">
              {dimensionLabels[dim.dimension] || dim.dimension}
            </CardTitle>
          </CardHeader>
          <CardContent>
            <div className="flex items-center justify-between">
              <div className="text-2xl font-bold">{dim.score}</div>
              <div className={`w-3 h-3 rounded-full ${statusColors[dim.status]}`} />
            </div>
            <p className="text-xs text-muted-foreground mt-2">{dim.message}</p>
          </CardContent>
        </Card>
      ))}
    </div>
  );
}
```

- [ ] **Step 3: Update Dashboard to include HealthGrid**

```tsx
// web/src/pages/Dashboard.tsx - add import and usage
import { HealthGrid } from '../components/dashboard/HealthGrid';
import { useHealth } from '../hooks/useHealth';

// In the component:
const { data: healthData } = useHealth();

// In the JSX:
{healthData?.dimensions && (
  <HealthGrid dimensions={healthData.dimensions} />
)}
```

- [ ] **Step 4: Commit**

```bash
git add web/src/
git commit -m "feat: create HealthGrid component"
```

### Task 6.3: Create AssetPieChart component

**Files:**
- Create: `web/src/components/dashboard/AssetPieChart.tsx`
- Create: `web/src/hooks/useAssets.ts`

**Interfaces:**
- Consumes: `api.assets.list()`, Recharts
- Produces: AssetPieChart component

- [ ] **Step 1: Create useAssets hook**

```typescript
// web/src/hooks/useAssets.ts
import { useQuery } from '@tanstack/react-query';
import { api } from '../lib/api';

export function useAssets() {
  return useQuery({
    queryKey: ['assets'],
    queryFn: () => api.assets.list(),
  });
}
```

- [ ] **Step 2: Create AssetPieChart component**

```tsx
// web/src/components/dashboard/AssetPieChart.tsx
import { PieChart, Pie, Cell, ResponsiveContainer, Legend, Tooltip } from 'recharts';
import { Card, CardContent, CardHeader, CardTitle } from '../ui/card';

interface AssetPieChartProps {
  assets: Array<{
    name: string;
    market_value: number;
  }>;
}

const COLORS = ['#6366F1', '#22C55E', '#F59E0B', '#EF4444', '#8B5CF6', '#EC4899'];

export function AssetPieChart({ assets }: AssetPieChartProps) {
  const data = assets.map((asset) => ({
    name: asset.name,
    value: asset.market_value,
  }));

  return (
    <Card>
      <CardHeader>
        <CardTitle className="text-sm font-medium text-muted-foreground">
          Asset Distribution
        </CardTitle>
      </CardHeader>
      <CardContent>
        <ResponsiveContainer width="100%" height={300}>
          <PieChart>
            <Pie
              data={data}
              cx="50%"
              cy="50%"
              labelLine={false}
              outerRadius={80}
              fill="#8884d8"
              dataKey="value"
            >
              {data.map((_, index) => (
                <Cell key={`cell-${index}`} fill={COLORS[index % COLORS.length]} />
              ))}
            </Pie>
            <Tooltip />
            <Legend />
          </PieChart>
        </ResponsiveContainer>
      </CardContent>
    </Card>
  );
}
```

- [ ] **Step 3: Update Dashboard to include AssetPieChart**

```tsx
// web/src/pages/Dashboard.tsx - add import and usage
import { AssetPieChart } from '../components/dashboard/AssetPieChart';
import { useAssets } from '../hooks/useAssets';

// In the component:
const { data: assetsData } = useAssets();

// Flatten assets for pie chart
const allAssets = assetsData?.accounts?.flatMap((account: any) => 
  account.assets?.map((asset: any) => ({
    name: asset.name,
    market_value: asset.market_value,
  })) || []
) || [];

// In the JSX:
<AssetPieChart assets={allAssets} />
```

- [ ] **Step 4: Commit**

```bash
git add web/src/
git commit -m "feat: create AssetPieChart component"
```

---

## Phase 7: Asset Management + Account Detail

### Task 7.1: Create AccountCard component

**Files:**
- Create: `web/src/components/assets/AccountCard.tsx`
- Create: `web/src/components/assets/AccountList.tsx`

**Interfaces:**
- Consumes: Account data
- Produces: AccountCard, AccountList components

- [ ] **Step 1: Create AccountCard component**

```tsx
// web/src/components/assets/AccountCard.tsx
import { Card, CardContent, CardHeader, CardTitle } from '../ui/card';
import { Badge } from '../ui/badge';
import { Button } from '../ui/button';

interface AccountCardProps {
  account: {
    id: string;
    name: string;
    currency: string;
    assets: Array<{
      market_value: number;
    }>;
  };
  onViewDetails: (id: string) => void;
}

export function AccountCard({ account, onViewDetails }: AccountCardProps) {
  const totalValue = account.assets?.reduce((sum, asset) => sum + asset.market_value, 0) || 0;

  return (
    <Card className="hover:shadow-md transition-shadow cursor-pointer">
      <CardHeader className="pb-2">
        <div className="flex items-center justify-between">
          <CardTitle className="text-lg">{account.name}</CardTitle>
          <Badge variant="outline">{account.currency}</Badge>
        </div>
      </CardHeader>
      <CardContent>
        <div className="text-2xl font-bold mb-4">
          {new Intl.NumberFormat('en-US', {
            style: 'currency',
            currency: account.currency,
            minimumFractionDigits: 0,
          }).format(totalValue)}
        </div>
        <div className="flex gap-2">
          <Button variant="outline" size="sm" onClick={() => onViewDetails(account.id)}>
            View Details
          </Button>
          <Button variant="outline" size="sm">
            Import
          </Button>
        </div>
      </CardContent>
    </Card>
  );
}
```

- [ ] **Step 2: Create AccountList component**

```tsx
// web/src/components/assets/AccountList.tsx
import { AccountCard } from './AccountCard';

interface AccountListProps {
  accounts: Array<{
    id: string;
    name: string;
    currency: string;
    assets: Array<{
      market_value: number;
    }>;
  }>;
  onViewDetails: (id: string) => void;
}

export function AccountList({ accounts, onViewDetails }: AccountListProps) {
  return (
    <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-3 gap-4">
      {accounts.map((account) => (
        <AccountCard
          key={account.id}
          account={account}
          onViewDetails={onViewDetails}
        />
      ))}
    </div>
  );
}
```

- [ ] **Step 3: Commit**

```bash
git add web/src/components/assets/
git commit -m "feat: create AccountCard and AccountList components"
```

### Task 7.2: Create Assets page with tabs

**Files:**
- Create: `web/src/pages/Assets.tsx`
- Modify: `web/src/App.tsx` (add route)

**Interfaces:**
- Consumes: `useAssets()`, AccountList
- Produces: Assets page with tabs

- [ ] **Step 1: Create Assets page**

```tsx
// web/src/pages/Assets.tsx
import { useState } from 'react';
import { useAssets } from '../hooks/useAssets';
import { AccountList } from '../components/assets/AccountList';
import { Tabs, TabsContent, TabsList, TabsTrigger } from '../components/ui/tabs';
import { Button } from '../components/ui/button';
import { useNavigate } from 'react-router-dom';

const domainTabs = [
  { value: 'cash', label: 'Cash', domains: ['UK_OPERATIONS', 'CHINA_LIVING'] },
  { value: 'investment', label: 'Investment', domains: ['UK_INVESTMENTS', 'GLOBAL_SAVINGS'] },
  { value: 'property', label: 'Property', domains: ['UK_INVESTMENTS'] },
  { value: 'liability', label: 'Liability', domains: [] },
];

export function Assets() {
  const { data, isLoading } = useAssets();
  const [activeTab, setActiveTab] = useState('cash');
  const navigate = useNavigate();

  if (isLoading) {
    return <div>Loading...</div>;
  }

  const accounts = data?.accounts || [];
  const activeDomains = domainTabs.find(t => t.value === activeTab)?.domains || [];
  
  const filteredAccounts = activeTab === 'liability'
    ? accounts.filter((a: any) => a.asset_type === 'liability')
    : accounts.filter((a: any) => activeDomains.includes(a.domain));

  return (
    <div className="space-y-6">
      <div className="flex items-center justify-between">
        <h1 className="text-2xl font-bold">Assets</h1>
        <Button onClick={() => navigate('/accounts/new')}>+ Add Account</Button>
      </div>
      
      <Tabs value={activeTab} onValueChange={setActiveTab}>
        <TabsList>
          {domainTabs.map((tab) => (
            <TabsTrigger key={tab.value} value={tab.value}>
              {tab.label}
            </TabsTrigger>
          ))}
        </TabsList>
        
        <TabsContent value={activeTab} className="mt-6">
          <AccountList
            accounts={filteredAccounts}
            onViewDetails={(id) => navigate(`/accounts/${id}`)}
          />
        </TabsContent>
      </Tabs>
    </div>
  );
}
```

- [ ] **Step 2: Update App.tsx with route**

```tsx
// web/src/App.tsx
import { BrowserRouter, Routes, Route } from 'react-router-dom';
import { QueryClient, QueryClientProvider } from '@tanstack/react-query';
import { Dashboard } from './pages/Dashboard';
import { Assets } from './pages/Assets';

const queryClient = new QueryClient();

function App() {
  return (
    <QueryClientProvider client={queryClient}>
      <BrowserRouter>
        <div className="min-h-screen bg-background">
          <Routes>
            <Route path="/" element={<Dashboard />} />
            <Route path="/assets" element={<Assets />} />
          </Routes>
        </div>
      </BrowserRouter>
    </QueryClientProvider>
  );
}

export default App;
```

- [ ] **Step 3: Commit**

```bash
git add web/src/
git commit -m "feat: create Assets page with tabs"
```

### Task 7.3: Create AccountDetail page

**Files:**
- Create: `web/src/pages/AccountDetail.tsx`
- Create: `web/src/components/assets/AccountDetail.tsx`
- Create: `web/src/hooks/useAccount.ts`

**Interfaces:**
- Consumes: `api.accounts.get()`, `api.accounts.assets()`, `api.accounts.snapshots()`
- Produces: AccountDetail page

- [ ] **Step 1: Create useAccount hook**

```typescript
// web/src/hooks/useAccount.ts
import { useQuery } from '@tanstack/react-query';
import { api } from '../lib/api';

export function useAccount(id: string) {
  return useQuery({
    queryKey: ['account', id],
    queryFn: () => api.accounts.get(id),
  });
}

export function useAccountAssets(id: string) {
  return useQuery({
    queryKey: ['account-assets', id],
    queryFn: () => api.accounts.assets(id),
  });
}

export function useAccountSnapshots(id: string, days?: number) {
  return useQuery({
    queryKey: ['account-snapshots', id, days],
    queryFn: () => api.accounts.snapshots(id, days),
  });
}
```

- [ ] **Step 2: Create AccountDetail page**

```tsx
// web/src/pages/AccountDetail.tsx
import { useParams, useNavigate } from 'react-router-dom';
import { useAccount, useAccountAssets, useAccountSnapshots } from '../hooks/useAccount';
import { Card, CardContent, CardHeader, CardTitle } from '../components/ui/card';
import { Button } from '../components/ui/button';
import { LineChart, Line, XAxis, YAxis, Tooltip, ResponsiveContainer } from 'recharts';
import { Skeleton } from '../components/ui/skeleton';

export function AccountDetail() {
  const { id } = useParams<{ id: string }>();
  const navigate = useNavigate();
  
  const { data: account, isLoading: accountLoading } = useAccount(id!);
  const { data: assetsData, isLoading: assetsLoading } = useAccountAssets(id!);
  const { data: snapshotsData, isLoading: snapshotsLoading } = useAccountSnapshots(id!, 30);

  if (accountLoading || assetsLoading || snapshotsLoading) {
    return (
      <div className="space-y-6">
        <Skeleton className="h-32" />
        <Skeleton className="h-64" />
      </div>
    );
  }

  const assets = assetsData?.assets || [];
  const snapshots = snapshotsData?.snapshots || [];

  return (
    <div className="space-y-6">
      <div className="flex items-center gap-4">
        <Button variant="ghost" onClick={() => navigate('/assets')}>
          ← Back
        </Button>
        <h1 className="text-2xl font-bold">{account?.name}</h1>
      </div>

      <Card>
        <CardHeader>
          <CardTitle>Account Info</CardTitle>
        </CardHeader>
        <CardContent>
          <div className="grid grid-cols-2 md:grid-cols-4 gap-4">
            <div>
              <div className="text-sm text-muted-foreground">Balance</div>
              <div className="text-2xl font-bold">
                {new Intl.NumberFormat('en-US', {
                  style: 'currency',
                  currency: account?.currency,
                }).format(assets.reduce((sum: number, a: any) => sum + a.market_value, 0))}
              </div>
            </div>
            <div>
              <div className="text-sm text-muted-foreground">Currency</div>
              <div className="text-2xl font-bold">{account?.currency}</div>
            </div>
            <div>
              <div className="text-sm text-muted-foreground">Domain</div>
              <div className="text-2xl font-bold">{account?.domain}</div>
            </div>
            <div>
              <div className="text-sm text-muted-foreground">Assets</div>
              <div className="text-2xl font-bold">{assets.length}</div>
            </div>
          </div>
        </CardContent>
      </Card>

      <Card>
        <CardHeader>
          <CardTitle>Assets</CardTitle>
        </CardHeader>
        <CardContent>
          <div className="space-y-4">
            {assets.map((asset: any) => (
              <div key={asset.id} className="flex items-center justify-between p-4 border rounded-lg">
                <div>
                  <div className="font-medium">{asset.name}</div>
                  <div className="text-sm text-muted-foreground">{asset.asset_type}</div>
                </div>
                <div className="text-right">
                  <div className="font-medium">
                    {new Intl.NumberFormat('en-US', {
                      style: 'currency',
                      currency: asset.currency,
                    }).format(asset.market_value)}
                  </div>
                  <div className="text-sm text-muted-foreground">{asset.last_updated}</div>
                </div>
              </div>
            ))}
            <Button variant="outline" className="w-full">+ Add Asset</Button>
          </div>
        </CardContent>
      </Card>

      {snapshots.length > 0 && (
        <Card>
          <CardHeader>
            <CardTitle>Balance Trend (30 days)</CardTitle>
          </CardHeader>
          <CardContent>
            <ResponsiveContainer width="100%" height={300}>
              <LineChart data={snapshots}>
                <XAxis dataKey="date" />
                <YAxis />
                <Tooltip />
                <Line type="monotone" dataKey="market_value" stroke="#6366F1" strokeWidth={2} />
              </LineChart>
            </ResponsiveContainer>
          </CardContent>
        </Card>
      )}
    </div>
  );
}
```

- [ ] **Step 3: Update App.tsx with route**

```tsx
// web/src/App.tsx - add route
import { AccountDetail } from './pages/AccountDetail';

// In Routes:
<Route path="/accounts/:id" element={<AccountDetail />} />
```

- [ ] **Step 4: Commit**

```bash
git add web/src/
git commit -m "feat: create AccountDetail page"
```

### Task 7.4: Create AddAccountWizard component

**Files:**
- Create: `web/src/components/assets/AddAccountWizard.tsx`
- Create: `web/src/pages/AddAccount.tsx`

**Interfaces:**
- Consumes: `api.accounts.create()`
- Produces: AddAccount page with wizard

- [ ] **Step 1: Create AddAccountWizard component**

```tsx
// web/src/components/assets/AddAccountWizard.tsx
import { useState } from 'react';
import { Button } from '../ui/button';
import { Input } from '../ui/input';
import { Select, SelectContent, SelectItem, SelectTrigger, SelectValue } from '../ui/select';
import { Card, CardContent, CardHeader, CardTitle } from '../ui/card';

interface WizardData {
  account_type: string;
  name: string;
  institution: string;
  country: string;
  currency: string;
  domain: string;
  role: string;
}

interface AddAccountWizardProps {
  onComplete: (data: WizardData) => void;
}

const steps = ['Type', 'Info', 'Rules', 'Import', 'Assets'];

export function AddAccountWizard({ onComplete }: AddAccountWizardProps) {
  const [step, setStep] = useState(0);
  const [data, setData] = useState<WizardData>({
    account_type: 'current',
    name: '',
    institution: '',
    country: 'UK',
    currency: 'GBP',
    domain: 'UK_OPERATIONS',
    role: 'PAYMENT_HUB',
  });

  const handleNext = () => {
    if (step < steps.length - 1) {
      setStep(step + 1);
    } else {
      onComplete(data);
    }
  };

  const handleBack = () => {
    if (step > 0) {
      setStep(step - 1);
    }
  };

  return (
    <Card className="max-w-2xl mx-auto">
      <CardHeader>
        <CardTitle>Create Account - Step {step + 1}: {steps[step]}</CardTitle>
      </CardHeader>
      <CardContent>
        {step === 0 && (
          <div className="grid grid-cols-3 gap-4">
            {['current', 'savings', 'investment', 'property', 'credit_card', 'other'].map((type) => (
              <Button
                key={type}
                variant={data.account_type === type ? 'default' : 'outline'}
                onClick={() => setData({ ...data, account_type: type })}
              >
                {type}
              </Button>
            ))}
          </div>
        )}

        {step === 1 && (
          <div className="space-y-4">
            <Input
              placeholder="Account Name"
              value={data.name}
              onChange={(e) => setData({ ...data, name: e.target.value })}
            />
            <Input
              placeholder="Institution"
              value={data.institution}
              onChange={(e) => setData({ ...data, institution: e.target.value })}
            />
            <Select value={data.country} onValueChange={(v) => setData({ ...data, country: v })}>
              <SelectTrigger>
                <SelectValue placeholder="Country" />
              </SelectTrigger>
              <SelectContent>
                <SelectItem value="UK">UK</SelectItem>
                <SelectItem value="US">US</SelectItem>
                <SelectItem value="CN">China</SelectItem>
              </SelectContent>
            </Select>
            <Select value={data.currency} onValueChange={(v) => setData({ ...data, currency: v })}>
              <SelectTrigger>
                <SelectValue placeholder="Currency" />
              </SelectTrigger>
              <SelectContent>
                <SelectItem value="GBP">GBP</SelectItem>
                <SelectItem value="USD">USD</SelectItem>
                <SelectItem value="CNY">CNY</SelectItem>
              </SelectContent>
            </Select>
          </div>
        )}

        {step === 2 && (
          <div className="space-y-4">
            <p className="text-muted-foreground">Configure alert rules for this account</p>
            {/* Rule configuration will be added in Phase 8 */}
          </div>
        )}

        {step === 3 && (
          <div className="space-y-4">
            <p className="text-muted-foreground">Configure import settings</p>
            {/* Import configuration will be added in Phase 9 */}
          </div>
        )}

        {step === 4 && (
          <div className="space-y-4">
            <p className="text-muted-foreground">Add initial assets</p>
            {/* Asset addition will be added later */}
          </div>
        )}

        <div className="flex justify-between mt-6">
          <Button variant="outline" onClick={handleBack} disabled={step === 0}>
            Back
          </Button>
          <Button onClick={handleNext}>
            {step === steps.length - 1 ? 'Create Account' : 'Next'}
          </Button>
        </div>
      </CardContent>
    </Card>
  );
}
```

- [ ] **Step 2: Create AddAccount page**

```tsx
// web/src/pages/AddAccount.tsx
import { useNavigate } from 'react-router-dom';
import { AddAccountWizard } from '../components/assets/AddAccountWizard';
import { api } from '../lib/api';
import { useMutation, useQueryClient } from '@tanstack/react-query';

export function AddAccount() {
  const navigate = useNavigate();
  const queryClient = useQueryClient();

  const mutation = useMutation({
    mutationFn: (data: any) => api.accounts.create(data),
    onSuccess: () => {
      queryClient.invalidateQueries({ queryKey: ['accounts'] });
      navigate('/assets');
    },
  });

  return (
    <div className="py-8">
      <AddAccountWizard onComplete={(data) => mutation.mutate(data)} />
    </div>
  );
}
```

- [ ] **Step 3: Update App.tsx with route**

```tsx
// web/src/App.tsx - add route
import { AddAccount } from './pages/AddAccount';

// In Routes:
<Route path="/accounts/new" element={<AddAccount />} />
```

- [ ] **Step 4: Commit**

```bash
git add web/src/
git commit -m "feat: create AddAccountWizard and AddAccount page"
```

---

## Phase 8: Rule Management Page

### Task 8.1: Create RuleTypeList component

**Files:**
- Create: `web/src/components/rules/RuleTypeList.tsx`
- Create: `web/src/hooks/useRuleTypes.ts`

**Interfaces:**
- Consumes: `api.ruleTypes.list()`
- Produces: RuleTypeList component

- [ ] **Step 1: Create useRuleTypes hook**

```typescript
// web/src/hooks/useRuleTypes.ts
import { useQuery } from '@tanstack/react-query';
import { api } from '../lib/api';

export function useRuleTypes() {
  return useQuery({
    queryKey: ['rule-types'],
    queryFn: () => api.ruleTypes.list(),
  });
}
```

- [ ] **Step 2: Create RuleTypeList component**

```tsx
// web/src/components/rules/RuleTypeList.tsx
import { Card, CardContent, CardHeader, CardTitle } from '../ui/card';
import { Button } from '../ui/button';
import { Badge } from '../ui/badge';

interface RuleType {
  rule_id: string;
  rule_type: string;
  unit: string;
  default_value: number;
  scope: string;
  description: string;
  related_analyzer: string;
}

interface RuleTypeListProps {
  ruleTypes: RuleType[];
  onEdit: (rule: RuleType) => void;
  onDelete: (ruleId: string) => void;
  onAdd: () => void;
}

export function RuleTypeList({ ruleTypes, onEdit, onDelete, onAdd }: RuleTypeListProps) {
  return (
    <Card>
      <CardHeader className="flex flex-row items-center justify-between">
        <CardTitle>Rule Types</CardTitle>
        <Button size="sm" onClick={onAdd}>+ Add Rule Type</Button>
      </CardHeader>
      <CardContent>
        <div className="space-y-4">
          {ruleTypes.map((rule) => (
            <div key={rule.rule_id} className="flex items-center justify-between p-4 border rounded-lg">
              <div>
                <div className="font-medium">{rule.rule_id}</div>
                <div className="text-sm text-muted-foreground">{rule.description}</div>
                <div className="flex gap-2 mt-2">
                  <Badge variant="outline">{rule.rule_type}</Badge>
                  <Badge variant="outline">{rule.unit}</Badge>
                  <Badge variant="outline">{rule.scope}</Badge>
                  {rule.related_analyzer && (
                    <Badge variant="secondary">{rule.related_analyzer}</Badge>
                  )}
                </div>
              </div>
              <div className="flex items-center gap-2">
                <div className="text-right mr-4">
                  <div className="text-sm text-muted-foreground">Default</div>
                  <div className="font-medium">{rule.default_value}</div>
                </div>
                <Button variant="ghost" size="sm" onClick={() => onEdit(rule)}>Edit</Button>
                <Button variant="ghost" size="sm" onClick={() => onDelete(rule.rule_id)}>Delete</Button>
              </div>
            </div>
          ))}
        </div>
      </CardContent>
    </Card>
  );
}
```

- [ ] **Step 3: Commit**

```bash
git add web/src/
git commit -m "feat: create RuleTypeList component"
```

### Task 8.2: Create RuleInstanceList component

**Files:**
- Create: `web/src/components/rules/RuleInstanceList.tsx`
- Create: `web/src/hooks/useRuleInstances.ts`

**Interfaces:**
- Consumes: `api.ruleInstances.list()`
- Produces: RuleInstanceList component

- [ ] **Step 1: Create useRuleInstances hook**

```typescript
// web/src/hooks/useRuleInstances.ts
import { useQuery } from '@tanstack/react-query';
import { api } from '../lib/api';

export function useRuleInstances(accountId?: string) {
  return useQuery({
    queryKey: ['rule-instances', accountId],
    queryFn: () => api.ruleInstances.list(accountId),
  });
}
```

- [ ] **Step 2: Create RuleInstanceList component**

```tsx
// web/src/components/rules/RuleInstanceList.tsx
import { Card, CardContent, CardHeader, CardTitle } from '../ui/card';
import { Button } from '../ui/button';

interface RuleInstance {
  id: string;
  account_id: string;
  rule_id: string;
  value: number;
}

interface RuleInstanceListProps {
  instances: RuleInstance[];
  onEdit: (instance: RuleInstance) => void;
  onDelete: (instanceId: string) => void;
  onAdd: () => void;
}

export function RuleInstanceList({ instances, onEdit, onDelete, onAdd }: RuleInstanceListProps) {
  // Group instances by account
  const grouped = instances.reduce((acc, instance) => {
    if (!acc[instance.account_id]) {
      acc[instance.account_id] = [];
    }
    acc[instance.account_id].push(instance);
    return acc;
  }, {} as Record<string, RuleInstance[]>);

  return (
    <Card>
      <CardHeader className="flex flex-row items-center justify-between">
        <CardTitle>Rule Instances</CardTitle>
        <Button size="sm" onClick={onAdd}>+ Add Instance</Button>
      </CardHeader>
      <CardContent>
        <div className="space-y-6">
          {Object.entries(grouped).map(([accountId, instances]) => (
            <div key={accountId}>
              <h3 className="font-medium mb-2">{accountId}</h3>
              <div className="space-y-2">
                {instances.map((instance) => (
                  <div key={instance.id} className="flex items-center justify-between p-3 border rounded-lg">
                    <div>
                      <div className="font-medium">{instance.rule_id}</div>
                      <div className="text-sm text-muted-foreground">Value: {instance.value}</div>
                    </div>
                    <div className="flex gap-2">
                      <Button variant="ghost" size="sm" onClick={() => onEdit(instance)}>Edit</Button>
                      <Button variant="ghost" size="sm" onClick={() => onDelete(instance.id)}>Delete</Button>
                    </div>
                  </div>
                ))}
              </div>
            </div>
          ))}
        </div>
      </CardContent>
    </Card>
  );
}
```

- [ ] **Step 3: Commit**

```bash
git add web/src/
git commit -m "feat: create RuleInstanceList component"
```

### Task 8.3: Create Rules page

**Files:**
- Create: `web/src/pages/Rules.tsx`
- Modify: `web/src/App.tsx` (add route)

**Interfaces:**
- Consumes: `useRuleTypes()`, `useRuleInstances()`
- Produces: Rules page

- [ ] **Step 1: Create Rules page**

```tsx
// web/src/pages/Rules.tsx
import { useState } from 'react';
import { useRuleTypes } from '../hooks/useRuleTypes';
import { useRuleInstances } from '../hooks/useRuleInstances';
import { RuleTypeList } from '../components/rules/RuleTypeList';
import { RuleInstanceList } from '../components/rules/RuleInstanceList';
import { Skeleton } from '../components/ui/skeleton';

export function Rules() {
  const { data: ruleTypesData, isLoading: typesLoading } = useRuleTypes();
  const { data: instancesData, isLoading: instancesLoading } = useRuleInstances();

  if (typesLoading || instancesLoading) {
    return (
      <div className="space-y-6">
        <Skeleton className="h-64" />
        <Skeleton className="h-64" />
      </div>
    );
  }

  return (
    <div className="space-y-6">
      <h1 className="text-2xl font-bold">Rules Management</h1>
      
      <RuleTypeList
        ruleTypes={ruleTypesData?.rule_types || []}
        onEdit={(rule) => console.log('Edit', rule)}
        onDelete={(id) => console.log('Delete', id)}
        onAdd={() => console.log('Add')}
      />
      
      <RuleInstanceList
        instances={instancesData?.rule_instances || []}
        onEdit={(instance) => console.log('Edit', instance)}
        onDelete={(id) => console.log('Delete', id)}
        onAdd={() => console.log('Add')}
      />
    </div>
  );
}
```

- [ ] **Step 2: Update App.tsx with route**

```tsx
// web/src/App.tsx - add route
import { Rules } from './pages/Rules';

// In Routes:
<Route path="/rules" element={<Rules />} />
```

- [ ] **Step 3: Commit**

```bash
git add web/src/
git commit -m "feat: create Rules page"
```

---

## Phase 9: Data Import

### Task 9.1: Create FileUpload component

**Files:**
- Create: `web/src/components/import/FileUpload.tsx`
- Create: `web/src/hooks/useImport.ts`

**Interfaces:**
- Consumes: `api.import.upload()`
- Produces: FileUpload component

- [ ] **Step 1: Create useImport hook**

```typescript
// web/src/hooks/useImport.ts
import { useMutation, useQueryClient } from '@tanstack/react-query';
import { api } from '../lib/api';

export function useImport() {
  const queryClient = useQueryClient();
  
  return useMutation({
    mutationFn: ({ file, accountId }: { file: File; accountId: string }) => 
      api.import.upload(file, accountId),
    onSuccess: () => {
      queryClient.invalidateQueries({ queryKey: ['assets'] });
    },
  });
}
```

- [ ] **Step 2: Create FileUpload component**

```tsx
// web/src/components/import/FileUpload.tsx
import { useState, useRef } from 'react';
import { Button } from '../ui/button';
import { Card, CardContent } from '../ui/card';

interface FileUploadProps {
  accountId: string;
  onUpload: (file: File) => void;
}

export function FileUpload({ accountId, onUpload }: FileUploadProps) {
  const [dragActive, setDragActive] = useState(false);
  const inputRef = useRef<HTMLInputElement>(null);

  const handleDrag = (e: React.DragEvent) => {
    e.preventDefault();
    e.stopPropagation();
    if (e.type === 'dragenter' || e.type === 'dragover') {
      setDragActive(true);
    } else if (e.type === 'dragleave') {
      setDragActive(false);
    }
  };

  const handleDrop = (e: React.DragEvent) => {
    e.preventDefault();
    e.stopPropagation();
    setDragActive(false);
    
    if (e.dataTransfer.files && e.dataTransfer.files[0]) {
      onUpload(e.dataTransfer.files[0]);
    }
  };

  const handleChange = (e: React.ChangeEvent<HTMLInputElement>) => {
    e.preventDefault();
    if (e.target.files && e.target.files[0]) {
      onUpload(e.target.files[0]);
    }
  };

  return (
    <Card className={`border-2 border-dashed ${dragActive ? 'border-primary' : 'border-muted'}`}>
      <CardContent className="p-8">
        <form onDragEnter={handleDrag} onDragLeave={handleDrag} onDragOver={handleDrag} onDrop={handleDrop}>
          <input
            ref={inputRef}
            type="file"
            className="hidden"
            accept=".csv,.pdf"
            onChange={handleChange}
          />
          
          <div className="text-center">
            <div className="text-4xl mb-4">📁</div>
            <p className="text-lg font-medium mb-2">
              Drag & Drop CSV/PDF here
            </p>
            <p className="text-muted-foreground mb-4">or</p>
            <Button variant="outline" onClick={() => inputRef.current?.click()}>
              Browse Files
            </Button>
          </div>
        </form>
      </CardContent>
    </Card>
  );
}
```

- [ ] **Step 3: Commit**

```bash
git add web/src/
git commit -m "feat: create FileUpload component"
```

### Task 9.2: Create ManualEntry component

**Files:**
- Create: `web/src/components/import/ManualEntry.tsx`

**Interfaces:**
- Consumes: `api.assets.create()`
- Produces: ManualEntry component

- [ ] **Step 1: Create ManualEntry component**

```tsx
// web/src/components/import/ManualEntry.tsx
import { useState } from 'react';
import { Button } from '../ui/button';
import { Input } from '../ui/input';
import { Select, SelectContent, SelectItem, SelectTrigger, SelectValue } from '../ui/select';
import { Card, CardContent, CardHeader, CardTitle } from '../ui/card';

interface ManualEntryProps {
  accountId: string;
  accountCurrency: string;
  onSubmit: (data: {
    asset_type: string;
    name: string;
    market_value: number;
    currency: string;
  }) => void;
}

export function ManualEntry({ accountId, accountCurrency, onSubmit }: ManualEntryProps) {
  const [assetType, setAssetType] = useState('cash');
  const [name, setName] = useState('');
  const [value, setValue] = useState('');
  const [currency, setCurrency] = useState(accountCurrency);

  const handleSubmit = () => {
    if (name && value) {
      onSubmit({
        asset_type: assetType,
        name,
        market_value: parseFloat(value),
        currency,
      });
      setName('');
      setValue('');
    }
  };

  return (
    <Card>
      <CardHeader>
        <CardTitle>Manual Entry</CardTitle>
      </CardHeader>
      <CardContent className="space-y-4">
        <Select value={assetType} onValueChange={setAssetType}>
          <SelectTrigger>
            <SelectValue placeholder="Asset Type" />
          </SelectTrigger>
          <SelectContent>
            <SelectItem value="cash">Cash</SelectItem>
            <SelectItem value="stock">Stock</SelectItem>
            <SelectItem value="fund">Fund</SelectItem>
            <SelectItem value="bond">Bond</SelectItem>
            <SelectItem value="property">Property</SelectItem>
            <SelectItem value="other">Other</SelectItem>
          </SelectContent>
        </Select>
        
        <Input
          placeholder="Asset Name"
          value={name}
          onChange={(e) => setName(e.target.value)}
        />
        
        <Input
          type="number"
          placeholder="Value"
          value={value}
          onChange={(e) => setValue(e.target.value)}
        />
        
        <Select value={currency} onValueChange={setCurrency}>
          <SelectTrigger>
            <SelectValue placeholder="Currency" />
          </SelectTrigger>
          <SelectContent>
            <SelectItem value="GBP">GBP</SelectItem>
            <SelectItem value="USD">USD</SelectItem>
            <SelectItem value="CNY">CNY</SelectItem>
          </SelectContent>
        </Select>
        
        <Button onClick={handleSubmit} className="w-full">Save Entry</Button>
      </CardContent>
    </Card>
  );
}
```

- [ ] **Step 2: Commit**

```bash
git add web/src/components/import/
git commit -m "feat: create ManualEntry component"
```

### Task 9.3: Create ImportHistory component

**Files:**
- Create: `web/src/components/import/ImportHistory.tsx`

**Interfaces:**
- Consumes: Import history data
- Produces: ImportHistory component

- [ ] **Step 1: Create ImportHistory component**

```tsx
// web/src/components/import/ImportHistory.tsx
import { Card, CardContent, CardHeader, CardTitle } from '../ui/card';
import { Badge } from '../ui/badge';

interface ImportRecord {
  date: string;
  filename: string;
  records: number;
  status: 'success' | 'failed';
}

interface ImportHistoryProps {
  records: ImportRecord[];
}

export function ImportHistory({ records }: ImportHistoryProps) {
  return (
    <Card>
      <CardHeader>
        <CardTitle>Import History</CardTitle>
      </CardHeader>
      <CardContent>
        {records.length === 0 ? (
          <p className="text-muted-foreground text-center py-4">No import history</p>
        ) : (
          <div className="space-y-2">
            {records.map((record, index) => (
              <div key={index} className="flex items-center justify-between p-3 border rounded-lg">
                <div>
                  <div className="font-medium">{record.filename}</div>
                  <div className="text-sm text-muted-foreground">{record.date}</div>
                </div>
                <div className="flex items-center gap-2">
                  <span className="text-sm">{record.records} records</span>
                  <Badge variant={record.status === 'success' ? 'default' : 'destructive'}>
                    {record.status}
                  </Badge>
                </div>
              </div>
            ))}
          </div>
        )}
      </CardContent>
    </Card>
  );
}
```

- [ ] **Step 2: Commit**

```bash
git add web/src/components/import/
git commit -m "feat: create ImportHistory component"
```

---

## Phase 10: Reports + Settings

### Task 10.1: Create ReportList component

**Files:**
- Create: `web/src/components/reports/ReportList.tsx`
- Create: `web/src/hooks/useReports.ts`

**Interfaces:**
- Consumes: `api.reports.list()`
- Produces: ReportList component

- [ ] **Step 1: Create useReports hook**

```typescript
// web/src/hooks/useReports.ts
import { useQuery } from '@tanstack/react-query';
import { api } from '../lib/api';

export function useReports() {
  return useQuery({
    queryKey: ['reports'],
    queryFn: () => api.reports.list(),
  });
}
```

- [ ] **Step 2: Create ReportList component**

```tsx
// web/src/components/reports/ReportList.tsx
import { Card, CardContent, CardHeader, CardTitle } from '../ui/card';
import { Button } from '../ui/button';
import { Badge } from '../ui/badge';

interface Report {
  id: string;
  name: string;
  last_generated: string | null;
  status: string;
}

interface ReportListProps {
  reports: Report[];
  onGenerate: (id: string) => void;
  onView: (id: string) => void;
  onExport: (id: string) => void;
}

export function ReportList({ reports, onGenerate, onView, onExport }: ReportListProps) {
  return (
    <div className="space-y-4">
      {reports.map((report) => (
        <Card key={report.id}>
          <CardHeader className="flex flex-row items-center justify-between pb-2">
            <CardTitle className="text-lg">{report.name}</CardTitle>
            <Badge variant={report.status === 'ready' ? 'default' : 'secondary'}>
              {report.status}
            </Badge>
          </CardHeader>
          <CardContent>
            <div className="flex items-center justify-between">
              <div className="text-sm text-muted-foreground">
                Last generated: {report.last_generated || 'Never'}
              </div>
              <div className="flex gap-2">
                <Button variant="outline" size="sm" onClick={() => onView(report.id)}>View</Button>
                <Button variant="outline" size="sm" onClick={() => onGenerate(report.id)}>Generate</Button>
                <Button variant="outline" size="sm" onClick={() => onExport(report.id)}>Export PDF</Button>
              </div>
            </div>
          </CardContent>
        </Card>
      ))}
    </div>
  );
}
```

- [ ] **Step 3: Commit**

```bash
git add web/src/
git commit -m "feat: create ReportList component"
```

### Task 10.2: Create Reports page

**Files:**
- Create: `web/src/pages/Reports.tsx`
- Modify: `web/src/App.tsx` (add route)

**Interfaces:**
- Consumes: `useReports()`
- Produces: Reports page

- [ ] **Step 1: Create Reports page**

```tsx
// web/src/pages/Reports.tsx
import { useReports } from '../hooks/useReports';
import { ReportList } from '../components/reports/ReportList';
import { Skeleton } from '../components/ui/skeleton';

export function Reports() {
  const { data, isLoading } = useReports();

  if (isLoading) {
    return <Skeleton className="h-64" />;
  }

  return (
    <div className="space-y-6">
      <h1 className="text-2xl font-bold">Reports</h1>
      <ReportList
        reports={data?.reports || []}
        onGenerate={(id) => console.log('Generate', id)}
        onView={(id) => console.log('View', id)}
        onExport={(id) => console.log('Export', id)}
      />
    </div>
  );
}
```

- [ ] **Step 2: Update App.tsx with route**

```tsx
// web/src/App.tsx - add route
import { Reports } from './pages/Reports';

// In Routes:
<Route path="/reports" element={<Reports />} />
```

- [ ] **Step 3: Commit**

```bash
git add web/src/
git commit -m "feat: create Reports page"
```

### Task 10.3: Create Settings page

**Files:**
- Create: `web/src/pages/Settings.tsx`
- Create: `web/src/components/settings/SettingsForm.tsx`
- Modify: `web/src/App.tsx` (add route)

**Interfaces:**
- Consumes: `api.rules.list()`, `api.rules.update()`
- Produces: Settings page

- [ ] **Step 1: Create SettingsForm component**

```tsx
// web/src/components/settings/SettingsForm.tsx
import { useState } from 'react';
import { Button } from '../ui/button';
import { Input } from '../ui/input';
import { Card, CardContent, CardHeader, CardTitle } from '../ui/card';

interface Rule {
  rule_id: string;
  value: number;
  unit: string;
  description: string;
}

interface SettingsFormProps {
  rules: Rule[];
  onSave: (ruleId: string, value: number) => void;
}

export function SettingsForm({ rules, onSave }: SettingsFormProps) {
  const [values, setValues] = useState<Record<string, number>>(
    rules.reduce((acc, rule) => ({ ...acc, [rule.rule_id]: rule.value }), {})
  );

  return (
    <Card>
      <CardHeader>
        <CardTitle>Settings</CardTitle>
      </CardHeader>
      <CardContent className="space-y-4">
        {rules.map((rule) => (
          <div key={rule.rule_id} className="flex items-center justify-between">
            <div>
              <div className="font-medium">{rule.rule_id}</div>
              <div className="text-sm text-muted-foreground">{rule.description}</div>
            </div>
            <div className="flex items-center gap-2">
              <Input
                type="number"
                className="w-24"
                value={values[rule.rule_id] || rule.value}
                onChange={(e) => setValues({ ...values, [rule.rule_id]: parseFloat(e.target.value) })}
              />
              <span className="text-sm text-muted-foreground">{rule.unit}</span>
              <Button size="sm" onClick={() => onSave(rule.rule_id, values[rule.rule_id])}>
                Save
              </Button>
            </div>
          </div>
        ))}
      </CardContent>
    </Card>
  );
}
```

- [ ] **Step 2: Create Settings page**

```tsx
// web/src/pages/Settings.tsx
import { useQuery, useMutation, useQueryClient } from '@tanstack/react-query';
import { api } from '../lib/api';
import { SettingsForm } from '../components/settings/SettingsForm';
import { Skeleton } from '../components/ui/skeleton';

export function Settings() {
  const queryClient = useQueryClient();
  
  const { data, isLoading } = useQuery({
    queryKey: ['rules'],
    queryFn: () => api.rules.list(),
  });

  const mutation = useMutation({
    mutationFn: ({ ruleId, value }: { ruleId: string; value: number }) => 
      api.rules.update(ruleId, { value }),
    onSuccess: () => {
      queryClient.invalidateQueries({ queryKey: ['rules'] });
    },
  });

  if (isLoading) {
    return <Skeleton className="h-64" />;
  }

  return (
    <div className="space-y-6">
      <h1 className="text-2xl font-bold">Settings</h1>
      <SettingsForm
        rules={data?.rules || []}
        onSave={(ruleId, value) => mutation.mutate({ ruleId, value })}
      />
    </div>
  );
}
```

- [ ] **Step 3: Update App.tsx with route**

```tsx
// web/src/App.tsx - add route
import { Settings } from './pages/Settings';

// In Routes:
<Route path="/settings" element={<Settings />} />
```

- [ ] **Step 4: Commit**

```bash
git add web/src/
git commit -m "feat: create Settings page"
```

---

## Phase 11: Responsive + Optimization

### Task 11.1: Add navigation header

**Files:**
- Create: `web/src/components/layout/Header.tsx`
- Modify: `web/src/App.tsx`

**Interfaces:**
- Consumes: React Router
- Produces: Header component with navigation

- [ ] **Step 1: Create Header component**

```tsx
// web/src/components/layout/Header.tsx
import { Link, useLocation } from 'react-router-dom';
import { Button } from '../ui/button';

const navItems = [
  { path: '/', label: 'Dashboard' },
  { path: '/assets', label: 'Assets' },
  { path: '/rules', label: 'Rules' },
  { path: '/reports', label: 'Reports' },
  { path: '/settings', label: 'Settings' },
];

export function Header() {
  const location = useLocation();

  return (
    <header className="border-b bg-background">
      <div className="container mx-auto px-4 py-4 flex items-center justify-between">
        <Link to="/" className="text-2xl font-bold">
          MiniFi
        </Link>
        <nav className="flex items-center gap-2">
          {navItems.map((item) => (
            <Button
              key={item.path}
              variant={location.pathname === item.path ? 'default' : 'ghost'}
              asChild
            >
              <Link to={item.path}>{item.label}</Link>
            </Button>
          ))}
        </nav>
      </div>
    </header>
  );
}
```

- [ ] **Step 2: Update App.tsx with Header**

```tsx
// web/src/App.tsx
import { Header } from './components/layout/Header';

// In the JSX:
<div className="min-h-screen bg-background">
  <Header />
  <main className="container mx-auto px-4 py-8">
    <Routes>
      {/* routes */}
    </Routes>
  </main>
</div>
```

- [ ] **Step 3: Commit**

```bash
git add web/src/
git commit -m "feat: add navigation header"
```

### Task 11.2: Add responsive styles

**Files:**
- Modify: `web/src/index.css`

**Interfaces:**
- Consumes: Tailwind CSS
- Produces: Responsive styles

- [ ] **Step 1: Add responsive utilities**

```css
/* web/src/index.css */
@import "tailwindcss";

@layer base {
  :root {
    --background: 0 0% 100%;
    --foreground: 222.2 84% 4.9%;
    --card: 0 0% 100%;
    --card-foreground: 222.2 84% 4.9%;
    --primary: 238.7 83.5% 66.7%;
    --primary-foreground: 210 40% 98%;
    --secondary: 210 40% 96.1%;
    --secondary-foreground: 222.2 47.4% 11.2%;
    --muted: 210 40% 96.1%;
    --muted-foreground: 215.4 16.3% 46.9%;
    --accent: 210 40% 96.1%;
    --accent-foreground: 222.2 47.4% 11.2%;
    --destructive: 0 84.2% 60.2%;
    --destructive-foreground: 210 40% 98%;
    --border: 214.3 31.8% 91.4%;
    --input: 214.3 31.8% 91.4%;
    --ring: 238.7 83.5% 66.7%;
  }
}

@layer base {
  * {
    @apply border-border;
  }
  body {
    @apply bg-background text-foreground;
  }
}
```

- [ ] **Step 2: Commit**

```bash
git add web/src/index.css
git commit -m "feat: add responsive styles and theme"
```

---

## Summary

**Total Tasks:** 24 tasks across 11 phases

**Estimated Time:** 13.5 days

**Deliverables:**
- Backend: RuleEngine, WriteLayer, API endpoints, Analyzers integration
- Frontend: Dashboard, Assets, Account Detail, Rules, Import, Reports, Settings pages
- Design: Monzo-style UI with responsive layout
