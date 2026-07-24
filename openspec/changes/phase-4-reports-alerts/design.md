# Technical Design: Phase 4 — Reports & Alerts

## Architecture Overview

```
┌─────────────────────────────────────────────────────────┐
│                      CLI Layer                          │
│  minifi report weekly │ minifi report monthly            │
│  minifi alerts                                       │
└─────────────────────────────────────────────────────────┘
                              │
                              ▼
┌─────────────────────────────────────────────────────────┐
│                  Report Engine                          │
│  ┌─────────────┐  ┌─────────────┐  ┌─────────────┐    │
│  │  Weekly     │  │  Monthly    │  │  Alerts     │    │
│  │  Check      │  │  CFO        │  │  Engine     │    │
│  └─────────────┘  └─────────────┘  └─────────────┘    │
└─────────────────────────────────────────────────────────┘
                              │
                              ▼
┌─────────────────────────────────────────────────────────┐
│              Data Layer (Phase 1-3)                     │
│  Assets │ Snapshots │ Properties │ Transactions        │
└─────────────────────────────────────────────────────────┘
```

## Key Components

### 1. Weekly Check Report (`src/reports/weekly_check.py`)

```python
class WeeklyCheckReport:
    def generate(self, date: str) -> str:
        """Generate lightweight weekly check markdown."""
        sections = [
            self._accounts_needing_update(),
            self._cash_positions(),
            self._anomalies(),
            self._upcoming_obligations(),
            self._action_items(),
        ]
        return "\n\n".join(sections)

    def _accounts_needing_update(self) -> str:
        """Which accounts have stale data."""
        # Check last_updated vs staleness_days rule

    def _cash_positions(self) -> str:
        """Current cash across all accounts."""

    def _anomalies(self) -> str:
        """Large changes from previous snapshot."""

    def _upcoming_obligations(self) -> str:
        """Known upcoming payments/bills."""

    def _action_items(self) -> str:
        """1-3 prioritized action items."""
```

### 2. Monthly CFO Report (`src/reports/monthly_cfo.py`)

```python
class MonthlyCFOReport:
    def generate(self, year: int, month: int) -> str:
        """Generate formal monthly CFO memo."""
        sections = [
            self._net_worth_summary(),
            self._domain_breakdown(),
            self._china_living_status(),
            self._uk_operations_status(),
            self._property_performance(),
            self._investment_allocation(),
            self._data_quality(),
            self._action_items(),
        ]
        return "\n\n".join(sections)
```

### 3. Alert Engine (`src/reports/alerts.py`)

```python
class AlertEngine:
    def check_all(self) -> list[Alert]:
        """Run all alert checks, return triggered alerts."""
        alerts = []
        alerts.extend(self._check_low_balances())
        alerts.extend(self._check_stale_accounts())
        alerts.extend(self._check_large_changes())
        alerts.extend(self._check_upcoming_payments())
        return alerts

    def _check_low_balances(self) -> list[Alert]:
        """Trigger when balance below threshold."""

    def _check_stale_accounts(self) -> list[Alert]:
        """Trigger when account not updated within staleness_days."""

    def _check_large_changes(self) -> list[Alert]:
        """Trigger when asset changes >20% from previous snapshot."""
```

### 4. Alert Rules (rules.yaml extension)

```yaml
alerts:
  balance_below:
    acct_barclays: 300
    acct_chase: 500
    acct_cmb: 50000
  stale_days:
    default: 30
    acct_barclays: 7
    acct_cmb: 14
  change_threshold_pct: 20
  upcoming_payment_days: 14
```

## CLI Commands

### `minifi report weekly`
```bash
minifi report weekly
# Outputs markdown weekly check to stdout
# Optional: --output report.md
```

### `minifi report monthly`
```bash
minifi report monthly --year 2026 --month 7
# Outputs formal CFO memo
```

### `minifi alerts`
```bash
minifi alerts
# Lists all triggered alerts
# Optional: --severity critical|warning|info
```

## Data Flow

### Weekly Check Flow
```
minifi report weekly
  → Query all accounts, check staleness
  → Query latest snapshots for cash positions
  → Compare with previous week snapshots
  → Check alert rules
  → Generate markdown report
  → Output to stdout or file
```

### Alert Check Flow
```
minifi alerts
  → Load rules.yaml alert thresholds
  → Query current balances
  → Query last update dates
  → Query previous snapshots for change detection
  → Trigger alerts where thresholds exceeded
  → Format and output alert list
```

## Report Format

### Weekly Check Output
```markdown
# Weekly Financial Check — 2026-07-12

## Accounts Needing Update
- ⚠️ acct_barclays: Last updated 10 days ago (threshold: 7 days)

## Cash Positions
| Account | Balance | Currency | Domain |
|---------|---------|----------|--------|
| acct_cmb | 100,000 | CNY | China Living |
| acct_barclays | 5,000 | GBP | UK Operations |

## Action Items
1. Update Barclays statement (stale 3 days)
2. RMB safety cushion below 6-month target
```

## Tests

### Unit Tests
- `test_weekly_check.py` — Test report generation with mock data
- `test_monthly_cfo.py` — Test CFO report sections
- `test_alerts.py` — Test each alert type triggers correctly
- `test_alert_no_false_positives.py` — Test alerts don't trigger when thresholds met

### Integration Tests
- `test_report_pipeline.py` — Full flow: data → reports → alerts

## Dependencies

No new dependencies.
