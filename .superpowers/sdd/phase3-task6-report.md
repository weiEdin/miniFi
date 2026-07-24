# Phase 3 — Task 6: Property CLI Commands

## Status: DONE

## What Was Built

Created `src/cli/property.py` with a Click command group (`property`) containing 5 commands:

| Command | Description |
|---------|-------------|
| `minifi property add` | Add a new property account (--id, --name, --address, --bedrooms, --mortgage-balance, --mortgage-rate) |
| `minifi property list` | List all properties with value, LTV, gross yield |
| `minifi property valuation` | Record a property valuation (--property, --value, --confidence, --notes) |
| `minifi property tx` | Record a rental income/expense transaction (--property, --type, --category, --amount, --date, --description) |
| `minifi property pnl` | Generate annual P&L statement (--property, --year) |

Registered in `src/cli/main.py` via `cli.add_command(property_group)`.

## Files Changed

- **New:** `src/cli/property.py` — Property CLI command group
- **Modified:** `src/cli/main.py` — Import and register property commands
- **New:** `tests/unit/test_property_cli.py` — 5 tests

## Test Summary

```
5/5 passed (property CLI)
99/99 passed (full suite)
```

Tests:
1. `test_property_list_shows_properties` — Lists properties with correct fields
2. `test_property_valuation_records_value` — Records valuation in DB
3. `test_property_tx_records_income` — Records income transaction
4. `test_property_tx_records_expense` — Records expense transaction
5. `test_property_pnl_shows_pnl` — Generates P&L with income, expenses, net income

## Lint

`ruff check src/` — all checks passed.

## Design Decisions

- Property accounts use `account_id="property"` to distinguish from financial accounts
- Properties store mortgage details in JSON `attributes` field (no separate mortgage model needed yet)
- P&L generation runs inside the DB session scope to avoid `DetachedInstanceError` on lazy-loaded ORM attributes
- Yield calculations (LTV, gross_yield) are computed at display time in `property list` using latest valuation
- `property add` creates an Asset with `market_value=0.0` — user must separately call `property valuation` to set value
