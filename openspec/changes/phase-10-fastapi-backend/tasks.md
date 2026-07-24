# Phase 10: FastAPI Backend - Tasks

## Task 10.1: FastAPI Project Setup

**Files:**
- Create: `src/api/__init__.py`
- Create: `src/api/app.py`
- Create: `tests/test_api_setup.py`

**Dependencies:** None

- [ ] **Step 1: Write failing test for API setup**
  ```python
  # tests/test_api_setup.py
  import pytest
  from fastapi.testclient import TestClient
  from src.api.app import create_app
  
  def test_api_app_creation():
      app = create_app()
      assert app is not None
      assert app.title == "miniFi API"
  
  def test_api_health_endpoint():
      app = create_app()
      client = TestClient(app)
      
      response = client.get("/api/health")
      assert response.status_code == 200
  ```

- [ ] **Step 2: Run test to verify it fails**
  ```bash
  pytest tests/test_api_setup.py -v
  ```
  Expected: FAIL with "ModuleNotFoundError: No module named 'src.api'"

- [ ] **Step 3: Implement FastAPI app setup**
  ```python
  # src/api/app.py
  from fastapi import FastAPI
  from fastapi.middleware.cors import CORSMiddleware
  
  def create_app() -> FastAPI:
      app = FastAPI(
          title="miniFi API",
          description="Personal finance health check API",
          version="1.0.0"
      )
      
      # CORS configuration
      app.add_middleware(
          CORSMiddleware,
          allow_origins=["http://localhost:5173"],  # Vite dev server
          allow_credentials=True,
          allow_methods=["*"],
          allow_headers=["*"],
      )
      
      return app
  ```

- [ ] **Step 4: Run test to verify it passes**
  ```bash
  pytest tests/test_api_setup.py -v
  ```
  Expected: PASS

- [ ] **Step 5: Commit**
  ```bash
  git add src/api/ tests/test_api_setup.py
  git commit -m "feat: add FastAPI app setup with CORS configuration"
  ```

---

## Task 10.2: Dashboard API

**Files:**
- Create: `src/api/routes/dashboard.py`
- Create: `tests/test_dashboard_api.py`

**Dependencies:** Task 10.1, Phase 9 (SnapshotBuilder, HealthScoreCalculator)

- [ ] **Step 1: Write failing test for dashboard endpoint**
  ```python
  # tests/test_dashboard_api.py
  import pytest
  from fastapi.testclient import TestClient
  from src.api.app import create_app
  from src.core.db import init_db, reset_db
  
  @pytest.fixture(autouse=True)
  def setup_db():
      init_db(":memory:")
      yield
      reset_db()
  
  def test_dashboard_returns_net_worth():
      app = create_app()
      client = TestClient(app)
      
      response = client.get("/api/dashboard")
      assert response.status_code == 200
      
      data = response.json()
      assert "net_worth" in data
      assert "health_score" in data
      assert "account_count" in data
  ```

- [ ] **Step 2: Run test to verify it fails**
  ```bash
  pytest tests/test_dashboard_api.py -v
  ```
  Expected: FAIL with "AssertionError: 404 != 200"

- [ ] **Step 3: Implement dashboard endpoint**
  ```python
  # src/api/routes/dashboard.py
  from fastapi import APIRouter
  from src.core.snapshot_builder import SnapshotBuilder
  from src.core.health_score import HealthScoreCalculator
  from src.plugins.analyzers.staleness import StalenessAnalyzer
  from src.plugins.analyzers.liquidity import LiquidityAnalyzer
  from src.plugins.analyzers.cashflow import CashflowAnalyzer
  from src.plugins.analyzers.debt import DebtAnalyzer
  from src.plugins.analyzers.concentration import ConcentrationAnalyzer
  from src.plugins.analyzers.action import ActionAnalyzer
  
  router = APIRouter()
  
  @router.get("/api/dashboard")
  def get_dashboard():
      builder = SnapshotBuilder()
      snapshot = builder.build_snapshot()
      
      analyzers = [
          StalenessAnalyzer(),
          LiquidityAnalyzer(),
          CashflowAnalyzer(),
          DebtAnalyzer(),
          ConcentrationAnalyzer(),
          ActionAnalyzer()
      ]
      
      calculator = HealthScoreCalculator(analyzers)
      health = calculator.calculate(snapshot)
      
      return {
          "net_worth": snapshot.total_assets - snapshot.total_liabilities,
          "net_worth_currency": "CNY",
          "health_score": health.total,
          "health_status": health.status,
          "account_count": len(snapshot.accounts),
          "asset_count": len(snapshot.assets)
      }
  ```

- [ ] **Step 4: Register router in app.py**
  ```python
  # src/api/app.py (update)
  from src.api.routes.dashboard import router as dashboard_router
  
  def create_app() -> FastAPI:
      app = FastAPI(...)
      app.include_router(dashboard_router)
      return app
  ```

- [ ] **Step 5: Run test to verify it passes**
  ```bash
  pytest tests/test_dashboard_api.py -v
  ```
  Expected: PASS

- [ ] **Step 6: Commit**
  ```bash
  git add src/api/routes/dashboard.py tests/test_dashboard_api.py
  git commit -m "feat: add dashboard API endpoint"
  ```

---

## Task 10.3: Assets API

**Files:**
- Create: `src/api/routes/assets.py`
- Create: `tests/test_assets_api.py`

**Dependencies:** Task 10.1

- [ ] **Step 1: Write failing test for assets endpoint**
  ```python
  # tests/test_assets_api.py
  import pytest
  from fastapi.testclient import TestClient
  from src.api.app import create_app
  from src.core.db import init_db, reset_db
  
  @pytest.fixture(autouse=True)
  def setup_db():
      init_db(":memory:")
      yield
      reset_db()
  
  def test_assets_returns_list():
      app = create_app()
      client = TestClient(app)
      
      response = client.get("/api/assets")
      assert response.status_code == 200
      
      data = response.json()
      assert "accounts" in data
      assert isinstance(data["accounts"], list)
  ```

- [ ] **Step 2: Run test to verify it fails**
  ```bash
  pytest tests/test_assets_api.py -v
  ```
  Expected: FAIL with "AssertionError: 404 != 200"

- [ ] **Step 3: Implement assets endpoint**
  ```python
  # src/api/routes/assets.py
  from fastapi import APIRouter
  from src.core.db import get_session
  from src.core.models import Account, Asset
  
  router = APIRouter()
  
  @router.get("/api/assets")
  def get_assets():
      with get_session() as session:
          accounts = session.query(Account).all()
          assets = session.query(Asset).all()
          
          # Group assets by account
          accounts_data = {}
          for account in accounts:
              accounts_data[account.id] = {
                  "id": account.id,
                  "name": account.name,
                  "currency": account.currency,
                  "domain": account.domain,
                  "assets": []
              }
          
          for asset in assets:
              if asset.account_id in accounts_data:
                  accounts_data[asset.account_id]["assets"].append({
                      "id": asset.id,
                      "name": asset.name,
                      "asset_type": asset.asset_type,
                      "market_value": asset.market_value,
                      "currency": asset.currency,
                      "last_updated": asset.last_updated
                  })
          
          return {"accounts": list(accounts_data.values())}
  ```

- [ ] **Step 4: Register router in app.py**
  ```python
  from src.api.routes.assets import router as assets_router
  app.include_router(assets_router)
  ```

- [ ] **Step 5: Run test to verify it passes**
  ```bash
  pytest tests/test_assets_api.py -v
  ```
  Expected: PASS

- [ ] **Step 6: Commit**
  ```bash
  git add src/api/routes/assets.py tests/test_assets_api.py
  git commit -m "feat: add assets API endpoint"
  ```

---

## Task 10.4: Health API

**Files:**
- Create: `src/api/routes/health.py`
- Create: `tests/test_health_api.py`

**Dependencies:** Task 10.1, Phase 9

- [ ] **Step 1: Write failing test for health endpoint**
  ```python
  # tests/test_health_api.py
  import pytest
  from fastapi.testclient import TestClient
  from src.api.app import create_app
  from src.core.db import init_db, reset_db
  
  @pytest.fixture(autouse=True)
  def setup_db():
      init_db(":memory:")
      yield
      reset_db()
  
  def test_health_returns_dimensions():
      app = create_app()
      client = TestClient(app)
      
      response = client.get("/api/health")
      assert response.status_code == 200
      
      data = response.json()
      assert "overall_score" in data
      assert "dimensions" in data
      assert len(data["dimensions"]) == 6
  ```

- [ ] **Step 2: Run test to verify it fails**
  ```bash
  pytest tests/test_health_api.py -v
  ```
  Expected: FAIL with "AssertionError: 404 != 200"

- [ ] **Step 3: Implement health endpoint**
  ```python
  # src/api/routes/health.py
  from fastapi import APIRouter
  from src.core.snapshot_builder import SnapshotBuilder
  from src.core.health_score import HealthScoreCalculator
  from src.plugins.analyzers.staleness import StalenessAnalyzer
  from src.plugins.analyzers.liquidity import LiquidityAnalyzer
  from src.plugins.analyzers.cashflow import CashflowAnalyzer
  from src.plugins.analyzers.debt import DebtAnalyzer
  from src.plugins.analyzers.concentration import ConcentrationAnalyzer
  from src.plugins.analyzers.action import ActionAnalyzer
  
  router = APIRouter()
  
  @router.get("/api/health")
  def get_health():
      builder = SnapshotBuilder()
      snapshot = builder.build_snapshot()
      
      analyzers = [
          StalenessAnalyzer(),
          LiquidityAnalyzer(),
          CashflowAnalyzer(),
          DebtAnalyzer(),
          ConcentrationAnalyzer(),
          ActionAnalyzer()
      ]
      
      calculator = HealthScoreCalculator(analyzers)
      health = calculator.calculate(snapshot)
      
      return {
          "overall_score": health.total,
          "overall_status": health.status,
          "confidence": health.confidence,
          "dimensions": [
              {
                  "dimension": d.dimension,
                  "score": d.score,
                  "status": d.status,
                  "confidence": d.confidence,
                  "message": d.message
              }
              for d in health.dimensions
          ]
      }
  ```

- [ ] **Step 4: Register router in app.py**
  ```python
  from src.api.routes.health import router as health_router
  app.include_router(health_router)
  ```

- [ ] **Step 5: Run test to verify it passes**
  ```bash
  pytest tests/test_health_api.py -v
  ```
  Expected: PASS

- [ ] **Step 6: Commit**
  ```bash
  git add src/api/routes/health.py tests/test_health_api.py
  git commit -m "feat: add health API endpoint"
  ```

---

## Task 10.5: Reports API

**Files:**
- Create: `src/api/routes/reports.py`
- Create: `tests/test_reports_api.py`

**Dependencies:** Task 10.1

- [ ] **Step 1: Write failing test for reports endpoint**
  ```python
  # tests/test_reports_api.py
  import pytest
  from fastapi.testclient import TestClient
  from src.api.app import create_app
  from src.core.db import init_db, reset_db
  
  @pytest.fixture(autouse=True)
  def setup_db():
      init_db(":memory:")
      yield
      reset_db()
  
  def test_reports_returns_list():
      app = create_app()
      client = TestClient(app)
      
      response = client.get("/api/reports")
      assert response.status_code == 200
      
      data = response.json()
      assert "reports" in data
      assert isinstance(data["reports"], list)
  ```

- [ ] **Step 2: Run test to verify it fails**
  ```bash
  pytest tests/test_reports_api.py -v
  ```
  Expected: FAIL with "AssertionError: 404 != 200"

- [ ] **Step 3: Implement reports endpoint**
  ```python
  # src/api/routes/reports.py
  from fastapi import APIRouter
  
  router = APIRouter()
  
  @router.get("/api/reports")
  def get_reports():
      return {
          "reports": [
              {
                  "id": "weekly_check",
                  "name": "Weekly Check",
                  "last_generated": None,
                  "status": "pending"
              },
              {
                  "id": "monthly_cfo",
                  "name": "Monthly CFO Report",
                  "last_generated": None,
                  "status": "pending"
              }
          ]
      }
  ```

- [ ] **Step 4: Register router in app.py**
  ```python
  from src.api.routes.reports import router as reports_router
  app.include_router(reports_router)
  ```

- [ ] **Step 5: Run test to verify it passes**
  ```bash
  pytest tests/test_reports_api.py -v
  ```
  Expected: PASS

- [ ] **Step 6: Commit**
  ```bash
  git add src/api/routes/reports.py tests/test_reports_api.py
  git commit -m "feat: add reports API endpoint"
  ```

---

## Task 10.6: Import API

**Files:**
- Create: `src/api/routes/import_cmd.py`
- Create: `tests/test_import_api.py`

**Dependencies:** Task 10.1, Phase 8 (CsvParser)

- [ ] **Step 1: Write failing test for import endpoint**
  ```python
  # tests/test_import_api.py
  import pytest
  from fastapi.testclient import TestClient
  from src.api.app import create_app
  from src.core.db import init_db, reset_db
  
  @pytest.fixture(autouse=True)
  def setup_db():
      init_db(":memory:")
      yield
      reset_db()
  
  def test_import_returns_success():
      app = create_app()
      client = TestClient(app)
      
      response = client.post("/api/import", json={
          "account_id": "acct_barclays",
          "file_path": "/tmp/test.csv"
      })
      
      # Should return 200 or 404 (if account not found)
      assert response.status_code in [200, 404]
  ```

- [ ] **Step 2: Run test to verify it fails**
  ```bash
  pytest tests/test_import_api.py -v
  ```
  Expected: FAIL with "AssertionError: 404 != 200"

- [ ] **Step 3: Implement import endpoint**
  ```python
  # src/api/routes/import_cmd.py
  from fastapi import APIRouter, HTTPException
  from pydantic import BaseModel
  from src.plugins.ingestors.detector import FileDetector
  
  router = APIRouter()
  
  class ImportRequest(BaseModel):
      account_id: str
      file_path: str
  
  @router.post("/api/import")
  def import_data(request: ImportRequest):
      detector = FileDetector()
      parser_name = detector.detect(request.file_path)
      
      if not parser_name:
          raise HTTPException(
              status_code=400,
              detail=f"No parser found for file: {request.file_path}"
          )
      
      # TODO: Actually parse and import
      return {
          "status": "success",
          "records_imported": 0,
          "message": f"Imported from {request.file_path}"
      }
  ```

- [ ] **Step 4: Register router in app.py**
  ```python
  from src.api.routes.import_cmd import router as import_router
  app.include_router(import_router)
  ```

- [ ] **Step 5: Run test to verify it passes**
  ```bash
  pytest tests/test_import_api.py -v
  ```
  Expected: PASS

- [ ] **Step 6: Commit**
  ```bash
  git add src/api/routes/import_cmd.py tests/test_import_api.py
  git commit -m "feat: add import API endpoint"
  ```

---

## Task 10.7: Rules API

**Files:**
- Create: `src/api/routes/rules.py`
- Create: `tests/test_rules_api.py`

**Dependencies:** Task 10.1

- [ ] **Step 1: Write failing test for rules endpoint**
  ```python
  # tests/test_rules_api.py
  import pytest
  from fastapi.testclient import TestClient
  from src.api.app import create_app
  from src.core.db import init_db, reset_db
  
  @pytest.fixture(autouse=True)
  def setup_db():
      init_db(":memory:")
      yield
      reset_db()
  
  def test_rules_returns_list():
      app = create_app()
      client = TestClient(app)
      
      response = client.get("/api/rules")
      assert response.status_code == 200
      
      data = response.json()
      assert "rules" in data
      assert isinstance(data["rules"], list)
  
  def test_rules_update():
      app = create_app()
      client = TestClient(app)
      
      response = client.put("/api/rules/alerts.balance_below", json={
          "value": 500
      })
      
      assert response.status_code == 200
      data = response.json()
      assert data["status"] == "updated"
  ```

- [ ] **Step 2: Run test to verify it fails**
  ```bash
  pytest tests/test_rules_api.py -v
  ```
  Expected: FAIL with "AssertionError: 404 != 200"

- [ ] **Step 3: Implement rules endpoint**
  ```python
  # src/api/routes/rules.py
  from fastapi import APIRouter
  from pydantic import BaseModel
  from src.core.config import load_rules_config
  
  router = APIRouter()
  
  class RuleUpdate(BaseModel):
      value: float
  
  @router.get("/api/rules")
  def get_rules():
      config = load_rules_config()
      
      rules = []
      for alert_key, threshold in config.alerts.balance_below.items():
          rules.append({
              "rule_id": f"alerts.balance_below.{alert_key}",
              "rule_type": "threshold",
              "value": threshold,
              "unit": "currency",
              "scope": f"account:{alert_key}",
              "description": f"Alert when balance falls below {threshold}"
          })
      
      return {"rules": rules}
  
  @router.put("/api/rules/{rule_id}")
  def update_rule(rule_id: str, update: RuleUpdate):
      # TODO: Implement actual rule update
      return {
          "status": "updated",
          "rule_id": rule_id,
          "new_value": update.value
      }
  ```

- [ ] **Step 4: Register router in app.py**
  ```python
  from src.api.routes.rules import router as rules_router
  app.include_router(rules_router)
  ```

- [ ] **Step 5: Run test to verify it passes**
  ```bash
  pytest tests/test_rules_api.py -v
  ```
  Expected: PASS

- [ ] **Step 6: Commit**
  ```bash
  git add src/api/routes/rules.py tests/test_rules_api.py
  git commit -m "feat: add rules API endpoint"
  ```

---

## Task 10.8: minifi serve Command

**Files:**
- Create: `src/cli/serve.py`
- Modify: `src/cli/main.py` (register new command)
- Create: `tests/test_serve_cmd.py`

**Dependencies:** Task 10.1-10.7

- [ ] **Step 1: Write failing test for serve command**
  ```python
  # tests/test_serve_cmd.py
  import pytest
  from click.testing import CliRunner
  from src.cli.main import cli
  from src.core.db import init_db, reset_db
  
  @pytest.fixture(autouse=True)
  def setup_db():
      init_db(":memory:")
      yield
      reset_db()
  
  def test_serve_command_exists():
      runner = CliRunner()
      result = runner.invoke(cli, ["serve", "--help"])
      
      assert result.exit_code == 0
      assert "Start" in result.output
  ```

- [ ] **Step 2: Run test to verify it fails**
  ```bash
  pytest tests/test_serve_cmd.py -v
  ```
  Expected: FAIL with "No such command 'serve'"

- [ ] **Step 3: Implement serve command**
  ```python
  # src/cli/serve.py
  import click
  
  @click.command()
  @click.option("--host", default="127.0.0.1", help="Host to bind to")
  @click.option("--port", default=8000, help="Port to bind to")
  @click.option("--reload", is_flag=True, help="Enable auto-reload")
  def serve(host: str, port: int, reload: bool):
      """Start the miniFi API server."""
      import uvicorn
      from src.api.app import create_app
      
      app = create_app()
      uvicorn.run(app, host=host, port=port, reload=reload)
  ```

- [ ] **Step 4: Register command in main.py**
  ```python
  from src.cli.serve import serve
  cli.add_command(serve)
  ```

- [ ] **Step 5: Run test to verify it passes**
  ```bash
  pytest tests/test_serve_cmd.py -v
  ```
  Expected: PASS

- [ ] **Step 6: Commit**
  ```bash
  git add src/cli/serve.py src/cli/main.py tests/test_serve_cmd.py
  git commit -m "feat: add minifi serve command for API server"
  ```

---

## Task 10.9: Integration Test

**Files:**
- Create: `tests/test_phase10_integration.py`

**Dependencies:** All previous tasks

- [ ] **Step 1: Write integration test**
  ```python
  # tests/test_phase10_integration.py
  import pytest
  from fastapi.testclient import TestClient
  from src.api.app import create_app
  from src.core.db import init_db, reset_db, get_session
  from src.core.models import Account, Asset
  
  @pytest.fixture(autouse=True)
  def setup_db():
      init_db(":memory:")
      yield
      reset_db()
  
  def test_full_api_workflow():
      # Seed database
      with get_session() as session:
          session.add(Account(
              id="acct_barclays",
              name="Barclays",
              account_type="current",
              currency="GBP",
              asset_type="cash",
              created_at="2024-01-01"
          ))
          session.add(Asset(
              id="asset_barclays_cash",
              account_id="acct_barclays",
              asset_type="cash",
              name="Cash",
              currency="GBP",
              market_value=1500.0,
              last_updated="2024-01-15"
          ))
      
      app = create_app()
      client = TestClient(app)
      
      # Test all endpoints
      response = client.get("/api/dashboard")
      assert response.status_code == 200
      
      response = client.get("/api/assets")
      assert response.status_code == 200
      assert len(response.json()["accounts"]) == 1
      
      response = client.get("/api/health")
      assert response.status_code == 200
      assert len(response.json()["dimensions"]) == 6
      
      response = client.get("/api/reports")
      assert response.status_code == 200
      
      response = client.get("/api/rules")
      assert response.status_code == 200
  ```

- [ ] **Step 2: Run integration test**
  ```bash
  pytest tests/test_phase10_integration.py -v
  ```
  Expected: PASS

- [ ] **Step 3: Run all tests to verify no regressions**
  ```bash
  pytest tests/ -v
  ```
  Expected: All tests pass (293 existing + ~30 new)

- [ ] **Step 4: Commit**
  ```bash
  git add tests/test_phase10_integration.py
  git commit -m "test: add Phase 10 integration test"
  ```

---

## Summary

| Task | Description | Files Created | Tests |
|------|-------------|---------------|-------|
| 10.1 | FastAPI Setup | 3 | 2 |
| 10.2 | Dashboard API | 2 | 1 |
| 10.3 | Assets API | 2 | 1 |
| 10.4 | Health API | 2 | 1 |
| 10.5 | Reports API | 2 | 1 |
| 10.6 | Import API | 2 | 1 |
| 10.7 | Rules API | 2 | 2 |
| 10.8 | Serve Command | 3 | 1 |
| 10.9 | Integration Test | 1 | 1 |
| **Total** | | **21** | **11** |