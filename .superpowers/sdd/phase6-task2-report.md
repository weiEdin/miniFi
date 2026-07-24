# Phase 6 Task 2: Net Worth Curves — Report

## Status: DONE

## Files Created
- `src/core/backfill/curves.py` — `NetWorthCurves` class
- `tests/unit/test_net_worth_curves.py` — 4 tests

## Implementation

### `NetWorthCurves.generate(snapshots, fx_rates=None)`
- Groups snapshots by date
- Converts non-CNY values to CNY using provided fx_rates dict `{(from_ccy, to_ccy): rate}`
- Falls back to raw value if no fx_rate available (no-op conversion)
- Uses duck typing for `.domain` — snapshots without domain attribute default to `"UNKNOWN"`
- Returns sorted list of dicts with `date`, `total_cny`, `by_domain`, `by_currency`

### `NetWorthCurves.monthly_points(daily_data)`
- Keeps last data point per calendar month (month-end proxy)
- Returns sorted list

## Test Summary
- `test_generate_curves` — multi-date, multi-currency with FX conversion
- `test_generate_no_fx` — single snapshot, no fx_rates provided
- `test_monthly_points` — extracts month-end points from daily data
- `test_monthly_points_empty` — empty input returns empty list

**Full suite: 159 passed, ruff clean**

## Commit
- Commit created for implementation
