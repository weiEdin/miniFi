# Phase 3 — Task 7: Integration Test for UK Investment Property

## Status: DONE

## What was done

Created `tests/integration/test_property_pipeline.py` — a single integration test that exercises the full property lifecycle via CLI commands:

1. **Add property** — `minifi property add` with mortgage details, verified in DB
2. **Record valuation** — `minifi property valuation` with confirmed confidence
3. **Record income** — 12 monthly rent transactions (`minifi property tx --type income --category rent`)
4. **Record expenses** — maintenance, agent_fee, insurance via `minifi property tx --type expense`
5. **Generate P&L** — `minifi property pnl` verifying income (18,000), expenses (2,700), net (15,300)
6. **List properties** — `minifi property list` verifying property ID, name, LTV header present

All assertions verify both CLI output and database state.

## Test summary

```
tests/integration/test_property_pipeline.py::test_full_property_pipeline PASSED
100 passed in 0.83s (full suite)
```

## Files created

- `tests/integration/test_property_pipeline.py`
- `.superpowers/sdd/phase3-task7-report.md` (this file)
