# Phase 4 Task 1: Alert Engine Report

## Status: DONE

## Commit
- `a702d7f` — feat: add AlertEngine for Phase 4 Reports & Alerts

## What Was Built

### Files Created
1. `src/reports/__init__.py` — empty package init
2. `src/reports/alerts.py` — Alert dataclass + AlertEngine class
3. `tests/unit/test_alerts.py` — 10 unit tests

### Files Modified
4. `src/core/schemas.py` — added `AlertConfig` model to `RulesConfig`
5. `config/rules.yaml` — added `alerts` section with thresholds
6. `pyproject.toml` — added `UP017` to ruff ignore (datetime.UTC unavailable in Python 3.14)

## Implementation Details

### AlertEngine Methods
- `check_all(accounts, snapshots)` — runs all checks, returns triggered alerts
- `_check_low_balances(accounts, snapshots)` — triggers when account balance < configured threshold (severity: critical if <50%, warning otherwise)
- `_check_stale_accounts(accounts, snapshots)` — triggers when last snapshot > configured staleness days
- `_check_large_changes(snapshots)` — triggers when asset value changes > threshold % between snapshots (severity: critical if >2x threshold)

### Alert Config (rules.yaml)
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
```

### Bug Fixed
- Stale account detection failed silently due to naive vs timezone-aware datetime comparison. Added `tzinfo` guard when parsing date strings without timezone info.

## Test Summary
- 10/10 alert tests pass
- 110/110 total test suite passes
- Ruff clean (0 errors)
