# Phase 3 — Task 5: P&L Generator

**Status:** DONE  
**Commit:** `13f6468` feat(property): add PropertyPnL generator for annual P&L reporting

## Files Created

| File | Purpose |
|------|---------|
| `src/core/property/pnl.py` | `PropertyPnL.generate()` static method |
| `tests/unit/test_property_pnl.py` | 4 unit tests |

## Implementation

`PropertyPnL.generate(property_id, year, valuations, transactions)` filters transactions and valuations by year, then returns:

- `total_income` / `total_expenses` / `net_income` — from `tx_type == "income"` / `"expense"`
- `expense_breakdown` — `dict[category, amount]` for expense transactions
- `start_value` / `end_value` / `value_change` — from earliest/latest valuation dates in the year

## Test Summary

```
tests/unit/test_property_pnl.py  — 4 passed
  test_pnl_with_income_and_expenses  — mixed income/expense, valuation change
  test_pnl_no_transactions           — empty transaction list
  test_pnl_filters_other_years       — verifies year boundary filtering
  test_pnl_no_valuations             — missing valuations default to 0.0
```

Full suite: **94 passed**. Ruff: **clean**.
