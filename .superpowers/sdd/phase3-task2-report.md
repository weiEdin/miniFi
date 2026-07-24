# Phase 3 - Task 2: Property Config

## Status: DONE

## Summary

Extended `AccountConfig` with an optional `property_config` field and a UK rental property entry in `accounts.yaml`.

## Changes

### src/core/schemas.py
- Added `PropertyConfig` Pydantic model with fields: `address`, `bedrooms`, `mortgage_balance`, `mortgage_rate`, `monthly_rent`, `letting_agent_pct` (all optional, default None)
- Added `property_config: PropertyConfig | None = None` to `AccountConfig`

### config/accounts.yaml
- Added `prop_uk_1` account (`asset_type: property`, `account_type: property`, `domain: UK_INVESTMENTS`, `role: INVESTMENT_PROPERTY`) with full property_config block

### tests/unit/test_property_config.py
6 tests covering:
- YAML load round-trip for property account
- PropertyConfig field accessibility
- PropertyConfig defaults to None
- Non-property accounts have `property_config = None`
- AccountConfig without property_config works
- AccountConfig with property_config works

## Test Results

```
tests/unit/test_property_config.py - 6 passed
Full suite: 75 passed
ruff: All checks passed
```

## Commit

`d2352b5` feat: add PropertyConfig schema and UK rental property account
