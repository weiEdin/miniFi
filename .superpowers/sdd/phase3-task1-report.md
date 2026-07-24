# Phase 3 Task 1: Property Models — Report

## Status: DONE

## What Was Implemented

Added two new SQLAlchemy models to `src/core/models.py`:

1. **PropertyValuation** — Tracks property market value over time
   - Table: `property_valuations`
   - Unique constraint on `(property_id, date)`
   - Defaults: confidence="estimated", source="manual"
   - FK to `assets.id`

2. **RentalTransaction** — Records rental income and expenses
   - Table: `rental_transactions`
   - Columns: tx_type ("income"/"expense"), category (rent, maintenance, agent_fee, insurance, ground_rent, mortgage_interest, other)
   - Defaults: currency="GBP"
   - FK to `assets.id`

Both models include:
- `__repr__` methods following existing conventions
- Relationships back to `Asset` (valuations, rental_transactions)
- Alembic migration (auto-generated)

## Files Changed

| File | Change |
|------|--------|
| `src/core/models.py` | Added PropertyValuation, RentalTransaction models + Asset relationships |
| `alembic/versions/ee6b0daf3ff2_add_property_models.py` | New migration (auto-generated) |
| `tests/unit/test_property_models.py` | 11 new tests |

## Test Results

- **Property model tests**: 11/11 passed
- **Full test suite**: 69/69 passed (0.65s)
- **Ruff**: All checks passed

## Test Coverage

- Model creation and querying
- Default values
- Unique constraint enforcement (property_id + date)
- Same property, different dates allowed
- Required field validation
- Relationship back-population (Asset.valuations, Asset.rental_transactions)
- `__repr__` methods

## Commit

See git log for the commit message.
