# Phase 3 - Task 4: Yield Calculator

## Status: DONE

## Files Created

- `src/core/property/__init__.py` — empty package init
- `src/core/property/yield_calculator.py` — `YieldCalculator` class with 5 static methods
- `tests/unit/test_yield_calculator.py` — 11 tests

## Implementation

`YieldCalculator` is a stateless utility class with five `@staticmethod` methods:

| Method | Formula | Returns |
|---|---|---|
| `gross_yield` | `(annual_rent / property_value) * 100` | % |
| `net_yield` | `((annual_rent - annual_expenses) / property_value) * 100` | % |
| `cash_on_cash_return` | `(annual_net_cashflow / total_cash_invested) * 100` | % |
| `ltv` | `(mortgage_balance / property_value) * 100` | % |
| `interest_coverage` | `annual_rent / annual_mortgage_interest` | ratio |

All methods return `0.0` when the denominator is zero or negative.

## Test Summary

- 11 tests, all passing
- Covers: gross yield, net yield, cash-on-cash return, LTV, interest coverage
- Edge cases: zero denominators (5 tests), negative property value (1 test)

## Verification

- `pytest tests/unit/test_yield_calculator.py -v` — 11 passed
- `pytest --tb=short -q` — 90 passed (full suite)
- `ruff check src/` — All checks passed

## Commit

- `fc66986` — Add YieldCalculator with gross/net yield, cash-on-cash, LTV, interest coverage (+11 tests)
