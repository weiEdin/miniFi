# Phase 9: Health Analyzers - Design

## Overview

This design document specifies the implementation details for Phase 9: Health Analyzers. The goal is to implement the six core health dimension analyzers that calculate real health scores from actual financial data.

## Architecture

```
┌─────────────────────────────────────────────────────────┐
│                Health Score System                       │
│  HealthScoreCalculator ←── DimensionAnalyzers            │
└─────────────────────────────────────────────────────────┘
                           │
                           ▼
┌─────────────────────────────────────────────────────────┐
│              Dimension Analyzers (6)                     │
│  Staleness │ Liquidity │ Cashflow │ Debt │ Concentration │ Action
└─────────────────────────────────────────────────────────┘
                           │
                           ▼
┌─────────────────────────────────────────────────────────┐
│                Financial Snapshot                        │
│  Assets │ Liabilities │ Cashflow │ Metadata              │
└─────────────────────────────────────────────────────────┘
                           │
                           ▼
┌─────────────────────────────────────────────────────────┐
│                  Data Layer                              │
│  Database (SQLite) │ Config (YAML)                       │
└─────────────────────────────────────────────────────────┘
```

## Component Design

### 1. FinancialSnapshot Builder (`src/core/snapshot_builder.py`)

**Purpose:** Construct FinancialSnapshot from database records.

**Interface:**
```python
class SnapshotBuilder:
    def build_snapshot(self, date: str | None = None) -> FinancialSnapshot:
        """Build snapshot for given date (default: latest)."""
    
    def build_snapshot_series(self, start: str, end: str) -> list[FinancialSnapshot]:
        """Build daily snapshots for date range."""
```

**Data Sources:**
- Assets: Query Asset table, group by account_id
- Property: Query PropertyValuation table for latest valuations
- Liabilities: From accounts.yaml (mortgage_balance)
- Cashflow: Calculate from AssetSnapshot deltas (balance-difference method)
- Metadata: Timestamps, data completeness metrics

### 2. StalenessAnalyzer (`src/plugins/analyzers/staleness.py`)

**Purpose:** Analyze data freshness and completeness.

**Logic:**
```python
@register_analyzer("staleness")
class StalenessAnalyzer(AnalyzerBase):
    def analyze(self, snapshot: FinancialSnapshot) -> DimensionScore:
        # Check last_updated for each account
        # Calculate percentage of accounts with recent data (< staleness_days)
        # Green: >80% fresh, Yellow: 50-80%, Red: <50%
```

**Config Reference:** `reports.yaml` → `analyzer_staleness`

### 3. LiquidityAnalyzer (`src/plugins/analyzers/liquidity.py`)

**Purpose:** Analyze available cash vs monthly expenses.

**Logic:**
```python
@register_analyzer("liquidity")
class LiquidityAnalyzer(AnalyzerBase):
    def analyze(self, snapshot: FinancialSnapshot) -> DimensionScore:
        # Sum liquid assets (cash, savings)
        # Divide by monthly expenses (from config or calculated)
        # Green: >6 months, Yellow: 3-6 months, Red: <3 months
```

**Config Reference:** `rules.yaml` → `cushion.rmb_target_months`

### 4. CashflowAnalyzer (`src/plugins/analyzers/cashflow.py`)

**Purpose:** Analyze income vs expenses.

**Logic:**
```python
@register_analyzer("cashflow")
class CashflowAnalyzer(AnalyzerBase):
    def analyze(self, snapshot: FinancialSnapshot) -> DimensionScore:
        # Calculate monthly income and expenses from snapshots
        # Green: income > 1.5x expenses, Yellow: 1-1.5x, Red: <1x
```

### 5. DebtAnalyzer (`src/plugins/analyzers/debt.py`)

**Purpose:** Analyze debt levels.

**Logic:**
```python
@register_analyzer("debt")
class DebtAnalyzer(AnalyzerBase):
    def analyze(self, snapshot: FinancialSnapshot) -> DimensionScore:
        # Sum all liabilities
        # Divide by total assets
        # Green: <30%, Yellow: 30-50%, Red: >50%
```

### 6. ConcentrationAnalyzer (`src/plugins/analyzers/concentration.py`)

**Purpose:** Analyze asset/currency concentration.

**Logic:**
```python
@register_analyzer("concentration")
class ConcentrationAnalyzer(AnalyzerBase):
    def analyze(self, snapshot: FinancialSnapshot) -> DimensionScore:
        # Calculate single asset concentration (max asset / total)
        # Calculate currency concentration
        # Green: max <20%, Yellow: 20-40%, Red: >40%
```

### 7. ActionAnalyzer (`src/plugins/analyzers/action.py`)

**Purpose:** Analyze pending items.

**Logic:**
```python
@register_analyzer("action")
class ActionAnalyzer(AnalyzerBase):
    def analyze(self, snapshot: FinancialSnapshot) -> DimensionScore:
        # Count pending items in ActionLog
        # Check for overdue tasks
        # Green: 0 pending, Yellow: 1-3 pending, Red: >3 pending
```

## File Structure

```
src/core/
├── snapshot_builder.py      # SnapshotBuilder
src/plugins/analyzers/
├── __init__.py              # Register all analyzers
├── staleness.py             # StalenessAnalyzer
├── liquidity.py             # LiquidityAnalyzer
├── cashflow.py              # CashflowAnalyzer
├── debt.py                  # DebtAnalyzer
├── concentration.py         # ConcentrationAnalyzer
└── action.py                # ActionAnalyzer
tests/
├── test_snapshot_builder.py
├── test_staleness_analyzer.py
├── test_liquidity_analyzer.py
├── test_cashflow_analyzer.py
├── test_debt_analyzer.py
├── test_concentration_analyzer.py
└── test_action_analyzer.py
```

## Dependencies

No new dependencies required. Uses existing:
- SQLAlchemy for DB queries
- PluginRegistry for analyzer registration
- HealthScoreCalculator for final scoring

## Testing Strategy

- Unit tests for each analyzer with mocked FinancialSnapshot
- Unit tests for SnapshotBuilder with seeded database
- Integration test for full health scoring pipeline
- Test edge cases (empty data, missing accounts, etc.)

## Migration

No schema changes needed. Uses existing tables (accounts, assets, asset_snapshots, action_log).