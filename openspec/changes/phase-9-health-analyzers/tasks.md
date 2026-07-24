# Phase 9: Health Analyzers - Tasks

## Task 9.1: SnapshotBuilder

**Files:**
- Create: `src/core/snapshot_builder.py`
- Create: `tests/test_snapshot_builder.py`

**Dependencies:** None

- [ ] **Step 1: Write failing test for SnapshotBuilder**
  ```python
  # tests/test_snapshot_builder.py
  import pytest
  from datetime import datetime
  from src.core.snapshot_builder import SnapshotBuilder
  from src.core.db import init_db, reset_db, get_session
  from src.core.models import Account, Asset, AssetSnapshot
  
  @pytest.fixture(autouse=True)
  def setup_db():
      init_db(":memory:")
      yield
      reset_db()
  
  def test_build_snapshot_returns_financial_snapshot():
      # Seed database with test data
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
              market_value=1000.0,
              last_updated="2024-01-15"
          ))
      
      builder = SnapshotBuilder()
      snapshot = builder.build_snapshot()
      
      assert snapshot is not None
      assert snapshot.total_assets > 0
  
  def test_build_snapshot_includes_all_accounts():
      # Seed multiple accounts
      with get_session() as session:
          for i, acct_id in enumerate(["acct1", "acct2", "acct3"]):
              session.add(Account(
                  id=acct_id,
                  name=f"Account {i}",
                  account_type="current",
                  currency="GBP",
                  asset_type="cash",
                  created_at="2024-01-01"
              ))
              session.add(Asset(
                  id=f"asset_{acct_id}",
                  account_id=acct_id,
                  asset_type="cash",
                  name="Cash",
                  currency="GBP",
                  market_value=float(i * 1000),
                  last_updated="2024-01-15"
              ))
      
      builder = SnapshotBuilder()
      snapshot = builder.build_snapshot()
      
      assert len(snapshot.accounts) == 3
  ```

- [ ] **Step 2: Run test to verify it fails**
  ```bash
  pytest tests/test_snapshot_builder.py -v
  ```
  Expected: FAIL with "ModuleNotFoundError: No module named 'src.core.snapshot_builder'"

- [ ] **Step 3: Implement SnapshotBuilder**
  ```python
  # src/core/snapshot_builder.py
  from datetime import datetime
  from src.core.db import get_session
  from src.core.models import Account, Asset, AssetSnapshot, PropertyValuation
  from src.core.snapshot import FinancialSnapshot
  
  class SnapshotBuilder:
      def build_snapshot(self, date: str | None = None) -> FinancialSnapshot:
          """Build snapshot for given date (default: latest)."""
          if date is None:
              date = datetime.now().strftime("%Y-%m-%d")
          
          with get_session() as session:
              accounts = session.query(Account).all()
              assets = session.query(Asset).all()
              
              # Group assets by account
              accounts_data = {}
              for account in accounts:
                  account_assets = [a for a in assets if a.account_id == account.id]
                  accounts_data[account.id] = {
                      "account": account,
                      "assets": account_assets
                  }
              
              # Calculate totals
              total_assets = sum(
                  a.market_value or 0 for a in assets
                  if a.asset_type != "property"
              )
              
              # Get property values
              property_assets = [a for a in assets if a.asset_type == "property"]
              property_values = {}
              for prop in property_assets:
                  valuation = session.query(PropertyValuation).filter_by(
                      property_id=prop.id
                  ).order_by(PropertyValuation.date.desc()).first()
                  
                  if valuation:
                      property_values[prop.id] = valuation.estimated_value
                      total_assets += valuation.estimated_value
              
              return FinancialSnapshot(
                  date=date,
                  total_assets=total_assets,
                  total_liabilities=0,  # Will be calculated from config
                  accounts=accounts_data,
                  property_values=property_values,
                  metadata={
                      "asset_count": len(assets),
                      "account_count": len(accounts)
                  }
              )
  ```

- [ ] **Step 4: Run test to verify it passes**
  ```bash
  pytest tests/test_snapshot_builder.py -v
  ```
  Expected: PASS

- [ ] **Step 5: Commit**
  ```bash
  git add src/core/snapshot_builder.py tests/test_snapshot_builder.py
  git commit -m "feat: add SnapshotBuilder for constructing FinancialSnapshot from DB"
  ```

---

## Task 9.2: StalenessAnalyzer

**Files:**
- Create: `src/plugins/analyzers/staleness.py`
- Create: `tests/test_staleness_analyzer.py`

**Dependencies:** Task 9.1

- [ ] **Step 1: Write failing test for StalenessAnalyzer**
  ```python
  # tests/test_staleness_analyzer.py
  import pytest
  from datetime import datetime, timedelta
  from src.plugins.analyzers.staleness import StalenessAnalyzer
  from src.core.snapshot import FinancialSnapshot, AccountData
  
  def test_staleness_returns_dimension_score():
      snapshot = FinancialSnapshot(
          date="2024-01-15",
          total_assets=10000,
          total_liabilities=0,
          accounts={
              "acct1": AccountData(
                  account_id="acct1",
                  name="Barclays",
                  currency="GBP",
                  assets=[{"last_updated": "2024-01-15"}]
              )
          }
      )
      
      analyzer = StalenessAnalyzer()
      score = analyzer.analyze(snapshot)
      
      assert score.status == "green"
      assert score.value == 100.0
  
  def test_staleness_red_when_data_old():
      old_date = (datetime.now() - timedelta(days=30)).strftime("%Y-%m-%d")
      
      snapshot = FinancialSnapshot(
          date="2024-01-15",
          total_assets=10000,
          total_liabilities=0,
          accounts={
              "acct1": AccountData(
                  account_id="acct1",
                  name="Barclays",
                  currency="GBP",
                  assets=[{"last_updated": old_date}]
              )
          }
      )
      
      analyzer = StalenessAnalyzer()
      score = analyzer.analyze(snapshot)
      
      assert score.status == "red"
  ```

- [ ] **Step 2: Run test to verify it fails**
  ```bash
  pytest tests/test_staleness_analyzer.py -v
  ```
  Expected: FAIL with "ModuleNotFoundError: No module named 'src.plugins.analyzers.staleness'"

- [ ] **Step 3: Implement StalenessAnalyzer**
  ```python
  # src/plugins/analyzers/staleness.py
  from datetime import datetime, timedelta
  from src.plugins.analyzers.base import AnalyzerBase
  from src.core.registry import register_analyzer
  from src.core.schemas import DimensionScore
  
  @register_analyzer("staleness")
  class StalenessAnalyzer(AnalyzerBase):
      def analyze(self, snapshot) -> DimensionScore:
          """Analyze data freshness and completeness."""
          if not snapshot.accounts:
              return DimensionScore(
                  dimension="staleness",
                  status="red",
                  value=0,
                  message="No accounts found"
              )
          
          now = datetime.now()
          fresh_count = 0
          total_count = 0
          
          for account_data in snapshot.accounts.values():
              for asset in account_data.assets:
                  last_updated = asset.get("last_updated")
                  if last_updated:
                      total_count += 1
                      last_date = datetime.strptime(last_updated, "%Y-%m-%d")
                      days_old = (now - last_date).days
                      
                      # Get staleness threshold from config or default to 14 days
                      staleness_days = 14
                      if days_old <= staleness_days:
                          fresh_count += 1
          
          if total_count == 0:
              percentage = 0
          else:
              percentage = (fresh_count / total_count) * 100
          
          # Determine status
          if percentage >= 80:
              status = "green"
          elif percentage >= 50:
              status = "yellow"
          else:
              status = "red"
          
          return DimensionScore(
              dimension="staleness",
              status=status,
              value=percentage,
              message=f"{fresh_count}/{total_count} assets have recent data"
          )
  ```

- [ ] **Step 4: Run test to verify it passes**
  ```bash
  pytest tests/test_staleness_analyzer.py -v
  ```
  Expected: PASS

- [ ] **Step 5: Commit**
  ```bash
  git add src/plugins/analyzers/staleness.py tests/test_staleness_analyzer.py
  git commit -m "feat: add StalenessAnalyzer for data freshness analysis"
  ```

---

## Task 9.3: LiquidityAnalyzer

**Files:**
- Create: `src/plugins/analyzers/liquidity.py`
- Create: `tests/test_liquidity_analyzer.py`

**Dependencies:** Task 9.1

- [ ] **Step 1: Write failing test for LiquidityAnalyzer**
  ```python
  # tests/test_liquidity_analyzer.py
  import pytest
  from src.plugins.analyzers.liquidity import LiquidityAnalyzer
  from src.core.snapshot import FinancialSnapshot, AccountData
  
  def test_liquidity_green_when_high():
      snapshot = FinancialSnapshot(
          date="2024-01-15",
          total_assets=10000,
          total_liabilities=0,
          accounts={
              "acct1": AccountData(
                  account_id="acct1",
                  name="Barclays",
                  currency="GBP",
                  assets=[{"market_value": 10000, "asset_type": "cash"}]
              )
          }
      )
      
      analyzer = LiquidityAnalyzer(monthly_expenses=1000)
      score = analyzer.analyze(snapshot)
      
      assert score.status == "green"
      assert score.value == 10.0  # 10 months
  
  def test_liquidity_red_when_low():
      snapshot = FinancialSnapshot(
          date="2024-01-15",
          total_assets=1000,
          total_liabilities=0,
          accounts={
              "acct1": AccountData(
                  account_id="acct1",
                  name="Barclays",
                  currency="GBP",
                  assets=[{"market_value": 1000, "asset_type": "cash"}]
              )
          }
      )
      
      analyzer = LiquidityAnalyzer(monthly_expenses=500)
      score = analyzer.analyze(snapshot)
      
      assert score.status == "red"
      assert score.value == 2.0  # 2 months
  ```

- [ ] **Step 2: Run test to verify it fails**
  ```bash
  pytest tests/test_liquidity_analyzer.py -v
  ```
  Expected: FAIL with "ModuleNotFoundError: No module named 'src.plugins.analyzers.liquidity'"

- [ ] **Step 3: Implement LiquidityAnalyzer**
  ```python
  # src/plugins/analyzers/liquidity.py
  from src.plugins.analyzers.base import AnalyzerBase
  from src.core.registry import register_analyzer
  from src.core.schemas import DimensionScore
  
  @register_analyzer("liquidity")
  class LiquidityAnalyzer(AnalyzerBase):
      def __init__(self, monthly_expenses: float = 0):
          self.monthly_expenses = monthly_expenses
      
      def analyze(self, snapshot) -> DimensionScore:
          """Analyze available cash vs monthly expenses."""
          # Sum liquid assets (cash, savings)
          liquid_assets = 0
          for account_data in snapshot.accounts.values():
              for asset in account_data.assets:
                  if asset.get("asset_type") in ["cash", "savings"]:
                      liquid_assets += asset.get("market_value", 0)
          
          # Calculate months of expenses
          if self.monthly_expenses > 0:
              months = liquid_assets / self.monthly_expenses
          else:
              months = 0
          
          # Determine status (from rules.yaml)
          if months > 6:
              status = "green"
          elif months >= 3:
              status = "yellow"
          else:
              status = "red"
          
          return DimensionScore(
              dimension="liquidity",
              status=status,
              value=months,
              message=f"{months:.1f} months of expenses covered"
          )
  ```

- [ ] **Step 4: Run test to verify it passes**
  ```bash
  pytest tests/test_liquidity_analyzer.py -v
  ```
  Expected: PASS

- [ ] **Step 5: Commit**
  ```bash
  git add src/plugins/analyzers/liquidity.py tests/test_liquidity_analyzer.py
  git commit -m "feat: add LiquidityAnalyzer for cashflow months analysis"
  ```

---

## Task 9.4: CashflowAnalyzer

**Files:**
- Create: `src/plugins/analyzers/cashflow.py`
- Create: `tests/test_cashflow_analyzer.py`

**Dependencies:** Task 9.1

- [ ] **Step 1: Write failing test for CashflowAnalyzer**
  ```python
  # tests/test_cashflow_analyzer.py
  import pytest
  from src.plugins.analyzers.cashflow import CashflowAnalyzer
  from src.core.snapshot import FinancialSnapshot, AccountData
  
  def test_cashflow_green_when_positive():
      snapshot = FinancialSnapshot(
          date="2024-01-15",
          total_assets=10000,
          total_liabilities=0,
          accounts={},
          cashflow={"income": 5000, "expense": 2000}
      )
      
      analyzer = CashflowAnalyzer()
      score = analyzer.analyze(snapshot)
      
      assert score.status == "green"
      assert score.value == 2.5  # 2.5x ratio
  
  def test_cashflow_red_when_negative():
      snapshot = FinancialSnapshot(
          date="2024-01-15",
          total_assets=10000,
          total_liabilities=0,
          accounts={},
          cashflow={"income": 1000, "expense": 2000}
      )
      
      analyzer = CashflowAnalyzer()
      score = analyzer.analyze(snapshot)
      
      assert score.status == "red"
      assert score.value == 0.5  # 0.5x ratio
  ```

- [ ] **Step 2: Run test to verify it fails**
  ```bash
  pytest tests/test_cashflow_analyzer.py -v
  ```
  Expected: FAIL with "ModuleNotFoundError: No module named 'src.plugins.analyzers.cashflow'"

- [ ] **Step 3: Implement CashflowAnalyzer**
  ```python
  # src/plugins/analyzers/cashflow.py
  from src.plugins.analyzers.base import AnalyzerBase
  from src.core.registry import register_analyzer
  from src.core.schemas import DimensionScore
  
  @register_analyzer("cashflow")
  class CashflowAnalyzer(AnalyzerBase):
      def analyze(self, snapshot) -> DimensionScore:
          """Analyze income vs expenses."""
          income = snapshot.cashflow.get("income", 0)
          expense = snapshot.cashflow.get("expense", 0)
          
          if expense > 0:
              ratio = income / expense
          else:
              ratio = 0
          
          # Determine status
          if ratio >= 1.5:
              status = "green"
          elif ratio >= 1.0:
              status = "yellow"
          else:
              status = "red"
          
          return DimensionScore(
              dimension="cashflow",
              status=status,
              value=ratio,
              message=f"Income/Expense ratio: {ratio:.2f}"
          )
  ```

- [ ] **Step 4: Run test to verify it passes**
  ```bash
  pytest tests/test_cashflow_analyzer.py -v
  ```
  Expected: PASS

- [ ] **Step 5: Commit**
  ```bash
  git add src/plugins/analyzers/cashflow.py tests/test_cashflow_analyzer.py
  git commit -m "feat: add CashflowAnalyzer for income vs expense analysis"
  ```

---

## Task 9.5: DebtAnalyzer

**Files:**
- Create: `src/plugins/analyzers/debt.py`
- Create: `tests/test_debt_analyzer.py`

**Dependencies:** Task 9.1

- [ ] **Step 1: Write failing test for DebtAnalyzer**
  ```python
  # tests/test_debt_analyzer.py
  import pytest
  from src.plugins.analyzers.debt import DebtAnalyzer
  from src.core.snapshot import FinancialSnapshot, AccountData
  
  def test_debt_green_when_low():
      snapshot = FinancialSnapshot(
          date="2024-01-15",
          total_assets=100000,
          total_liabilities=20000,
          accounts={}
      )
      
      analyzer = DebtAnalyzer()
      score = analyzer.analyze(snapshot)
      
      assert score.status == "green"
      assert score.value == 20.0  # 20%
  
  def test_debt_red_when_high():
      snapshot = FinancialSnapshot(
          date="2024-01-15",
          total_assets=100000,
          total_liabilities=60000,
          accounts={}
      )
      
      analyzer = DebtAnalyzer()
      score = analyzer.analyze(snapshot)
      
      assert score.status == "red"
      assert score.value == 60.0  # 60%
  ```

- [ ] **Step 2: Run test to verify it fails**
  ```bash
  pytest tests/test_debt_analyzer.py -v
  ```
  Expected: FAIL with "ModuleNotFoundError: No module named 'src.plugins.analyzers.debt'"

- [ ] **Step 3: Implement DebtAnalyzer**
  ```python
  # src/plugins/analyzers/debt.py
  from src.plugins.analyzers.base import AnalyzerBase
  from src.core.registry import register_analyzer
  from src.core.schemas import DimensionScore
  
  @register_analyzer("debt")
  class DebtAnalyzer(AnalyzerBase):
      def analyze(self, snapshot) -> DimensionScore:
          """Analyze debt levels."""
          if snapshot.total_assets > 0:
              ratio = (snapshot.total_liabilities / snapshot.total_assets) * 100
          else:
              ratio = 0
          
          # Determine status
          if ratio < 30:
              status = "green"
          elif ratio < 50:
              status = "yellow"
          else:
              status = "red"
          
          return DimensionScore(
              dimension="debt",
              status=status,
              value=ratio,
              message=f"Debt/Asset ratio: {ratio:.1f}%"
          )
  ```

- [ ] **Step 4: Run test to verify it passes**
  ```bash
  pytest tests/test_debt_analyzer.py -v
  ```
  Expected: PASS

- [ ] **Step 5: Commit**
  ```bash
  git add src/plugins/analyzers/debt.py tests/test_debt_analyzer.py
  git commit -m "feat: add DebtAnalyzer for debt ratio analysis"
  ```

---

## Task 9.6: ConcentrationAnalyzer

**Files:**
- Create: `src/plugins/analyzers/concentration.py`
- Create: `tests/test_concentration_analyzer.py`

**Dependencies:** Task 9.1

- [ ] **Step 1: Write failing test for ConcentrationAnalyzer**
  ```python
  # tests/test_concentration_analyzer.py
  import pytest
  from src.plugins.analyzers.concentration import ConcentrationAnalyzer
  from src.core.snapshot import FinancialSnapshot, AccountData
  
  def test_concentration_green_when_diversified():
      snapshot = FinancialSnapshot(
          date="2024-01-15",
          total_assets=100000,
          total_liabilities=0,
          accounts={
              "acct1": AccountData(
                  account_id="acct1",
                  name="Barclays",
                  currency="GBP",
                  assets=[{"market_value": 15000, "asset_type": "cash"}]
              ),
              "acct2": AccountData(
                  account_id="acct2",
                  name="Chase",
                  currency="GBP",
                  assets=[{"market_value": 15000, "asset_type": "cash"}]
              ),
              "acct3": AccountData(
                  account_id="acct3",
                  name="CMB",
                  currency="CNY",
                  assets=[{"market_value": 70000, "asset_type": "cash"}]
              )
          }
      )
      
      analyzer = ConcentrationAnalyzer()
      score = analyzer.analyze(snapshot)
      
      assert score.status == "green"
      assert score.value == 70.0  # Max single asset is 70%
  
  def test_concentration_red_when_concentrated():
      snapshot = FinancialSnapshot(
          date="2024-01-15",
          total_assets=100000,
          total_liabilities=0,
          accounts={
              "acct1": AccountData(
                  account_id="acct1",
                  name="Barclays",
                  currency="GBP",
                  assets=[{"market_value": 80000, "asset_type": "cash"}]
              ),
              "acct2": AccountData(
                  account_id="acct2",
                  name="Chase",
                  currency="GBP",
                  assets=[{"market_value": 20000, "asset_type": "cash"}]
              )
          }
      )
      
      analyzer = ConcentrationAnalyzer()
      score = analyzer.analyze(snapshot)
      
      assert score.status == "red"
      assert score.value == 80.0  # 80% concentration
  ```

- [ ] **Step 2: Run test to verify it fails**
  ```bash
  pytest tests/test_concentration_analyzer.py -v
  ```
  Expected: FAIL with "ModuleNotFoundError: No module named 'src.plugins.analyzers.concentration'"

- [ ] **Step 3: Implement ConcentrationAnalyzer**
  ```python
  # src/plugins/analyzers/concentration.py
  from src.plugins.analyzers.base import AnalyzerBase
  from src.core.registry import register_analyzer
  from src.core.schemas import DimensionScore
  
  @register_analyzer("concentration")
  class ConcentrationAnalyzer(AnalyzerBase):
      def analyze(self, snapshot) -> DimensionScore:
          """Analyze asset/currency concentration."""
          if snapshot.total_assets == 0:
              return DimensionScore(
                  dimension="concentration",
                  status="red",
                  value=0,
                  message="No assets found"
              )
          
          # Find max single asset
          max_asset = 0
          for account_data in snapshot.accounts.values():
              for asset in account_data.assets:
                  value = asset.get("market_value", 0)
                  if value > max_asset:
                      max_asset = value
          
          # Calculate concentration percentage
          concentration = (max_asset / snapshot.total_assets) * 100
          
          # Determine status
          if concentration < 20:
              status = "green"
          elif concentration < 40:
              status = "yellow"
          else:
              status = "red"
          
          return DimensionScore(
              dimension="concentration",
              status=status,
              value=concentration,
              message=f"Max single asset: {concentration:.1f}%"
          )
  ```

- [ ] **Step 4: Run test to verify it passes**
  ```bash
  pytest tests/test_concentration_analyzer.py -v
  ```
  Expected: PASS

- [ ] **Step 5: Commit**
  ```bash
  git add src/plugins/analyzers/concentration.py tests/test_concentration_analyzer.py
  git commit -m "feat: add ConcentrationAnalyzer for asset concentration analysis"
  ```

---

## Task 9.7: ActionAnalyzer

**Files:**
- Create: `src/plugins/analyzers/action.py`
- Create: `tests/test_action_analyzer.py`

**Dependencies:** Task 9.1

- [ ] **Step 1: Write failing test for ActionAnalyzer**
  ```python
  # tests/test_action_analyzer.py
  import pytest
  from src.plugins.analyzers.action import ActionAnalyzer
  from src.core.snapshot import FinancialSnapshot, AccountData
  
  def test_action_green_when_no_pending():
      snapshot = FinancialSnapshot(
          date="2024-01-15",
          total_assets=10000,
          total_liabilities=0,
          accounts={},
          pending_actions=0
      )
      
      analyzer = ActionAnalyzer()
      score = analyzer.analyze(snapshot)
      
      assert score.status == "green"
      assert score.value == 0
  
  def test_action_red_when_many_pending():
      snapshot = FinancialSnapshot(
          date="2024-01-15",
          total_assets=10000,
          total_liabilities=0,
          accounts={},
          pending_actions=5
      )
      
      analyzer = ActionAnalyzer()
      score = analyzer.analyze(snapshot)
      
      assert score.status == "red"
      assert score.value == 5
  ```

- [ ] **Step 2: Run test to verify it fails**
  ```bash
  pytest tests/test_action_analyzer.py -v
  ```
  Expected: FAIL with "ModuleNotFoundError: No module named 'src.plugins.analyzers.action'"

- [ ] **Step 3: Implement ActionAnalyzer**
  ```python
  # src/plugins/analyzers/action.py
  from src.plugins.analyzers.base import AnalyzerBase
  from src.core.registry import register_analyzer
  from src.core.schemas import DimensionScore
  
  @register_analyzer("action")
  class ActionAnalyzer(AnalyzerBase):
      def analyze(self, snapshot) -> DimensionScore:
          """Analyze pending items."""
          pending = snapshot.pending_actions
          
          # Determine status
          if pending == 0:
              status = "green"
          elif pending <= 3:
              status = "yellow"
          else:
              status = "red"
          
          return DimensionScore(
              dimension="action",
              status=status,
              value=pending,
              message=f"{pending} pending actions"
          )
  ```

- [ ] **Step 4: Run test to verify it passes**
  ```bash
  pytest tests/test_action_analyzer.py -v
  ```
  Expected: PASS

- [ ] **Step 5: Commit**
  ```bash
  git add src/plugins/analyzers/action.py tests/test_action_analyzer.py
  git commit -m "feat: add ActionAnalyzer for pending items analysis"
  ```

---

## Task 9.8: Integration Test

**Files:**
- Create: `tests/test_phase9_integration.py`

**Dependencies:** All previous tasks

- [ ] **Step 1: Write integration test**
  ```python
  # tests/test_phase9_integration.py
  import pytest
  from src.core.db import init_db, reset_db, get_session
  from src.core.models import Account, Asset, AssetSnapshot
  from src.core.snapshot_builder import SnapshotBuilder
  from src.core.health_score import HealthScoreCalculator
  from src.plugins.analyzers.staleness import StalenessAnalyzer
  from src.plugins.analyzers.liquidity import LiquidityAnalyzer
  from src.plugins.analyzers.cashflow import CashflowAnalyzer
  from src.plugins.analyzers.debt import DebtAnalyzer
  from src.plugins.analyzers.concentration import ConcentrationAnalyzer
  from src.plugins.analyzers.action import ActionAnalyzer
  
  @pytest.fixture(autouse=True)
  def setup_db():
      init_db(":memory:")
      yield
      reset_db()
  
  def test_full_health_scoring_pipeline():
      # Seed database with test data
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
              market_value=5000.0,
              last_updated="2024-01-15"
          ))
      
      # Build snapshot
      builder = SnapshotBuilder()
      snapshot = builder.build_snapshot()
      
      # Create analyzers
      analyzers = [
          StalenessAnalyzer(),
          LiquidityAnalyzer(monthly_expenses=1000),
          CashflowAnalyzer(),
          DebtAnalyzer(),
          ConcentrationAnalyzer(),
          ActionAnalyzer()
      ]
      
      # Calculate health score
      calculator = HealthScoreCalculator(analyzers)
      score = calculator.calculate(snapshot)
      
      assert score.total >= 0
      assert score.total <= 100
      assert len(score.dimensions) == 6
  ```

- [ ] **Step 2: Run integration test**
  ```bash
  pytest tests/test_phase9_integration.py -v
  ```
  Expected: PASS

- [ ] **Step 3: Run all tests to verify no regressions**
  ```bash
  pytest tests/ -v
  ```
  Expected: All tests pass (234 existing + ~25 new)

- [ ] **Step 4: Commit**
  ```bash
  git add tests/test_phase9_integration.py
  git commit -m "test: add Phase 9 integration test"
  ```

---

## Summary

| Task | Description | Files Created | Tests |
|------|-------------|---------------|-------|
| 9.1 | SnapshotBuilder | 2 | 2 |
| 9.2 | StalenessAnalyzer | 2 | 2 |
| 9.3 | LiquidityAnalyzer | 2 | 2 |
| 9.4 | CashflowAnalyzer | 2 | 2 |
| 9.5 | DebtAnalyzer | 2 | 2 |
| 9.6 | ConcentrationAnalyzer | 2 | 2 |
| 9.7 | ActionAnalyzer | 2 | 2 |
| 9.8 | Integration Test | 1 | 1 |
| **Total** | | **17** | **15** |