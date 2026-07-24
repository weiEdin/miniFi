# Phase 5 Task 3: Stress Test Module

## Status: DONE

## Commit

`c190d78` — Add StressTest class with currency shock and void period simulations

## What Was Created

### src/core/cushion/stress.py
- `StressTest.currency_shock(positions, shock_pct)` — simulates currency move impact across multi-currency positions, returns per-position and aggregate CNY impact
- `StressTest.void_period(monthly_rent, months, monthly_expenses)` — models rental void period costs including ongoing expenses

### config/rules.yaml
Added `stress` section with default scenarios:
- `currency_shock_pct: [5, 10]`
- `void_months: [1, 2, 3]`

### tests/unit/test_stress_test.py
6 tests covering:
- Currency shock: positive shock, negative shock, empty positions
- Void period: with expenses, no expenses, single month

## Test Summary

- 6/6 new tests passing
- 143/143 full suite passing
- Ruff: all checks passed
