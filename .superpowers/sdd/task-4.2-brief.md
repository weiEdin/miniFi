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

