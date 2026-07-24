# Phase 4 — Task 2: Weekly Check Report

## Status: DONE

## Commits

- `71ae823` — feat(reports): add WeeklyCheckReport for phase 4

## Test Summary

- `tests/unit/test_weekly_check.py` — 2 tests, all passing
- Full suite: 112 passed
- Ruff: all checks passed

## Files Created

| File | Purpose |
|------|---------|
| `src/reports/weekly_check.py` | WeeklyCheckReport class |
| `tests/unit/test_weekly_check.py` | Unit tests |

## Implementation Notes

- Report sections: header (date), stale accounts, cash positions, alerts summary, action items
- Uses same `_make_account` / `_make_snapshot` helpers pattern as `test_alerts.py`
- Empty sections are omitted from output (filtered via `if s` in join)
- Action items capped at 3, sorted by severity (critical > warning > info)
- Stale detection uses `rules["stale_days"]` with configurable per-account thresholds
