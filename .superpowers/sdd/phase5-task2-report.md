# Phase 5 — Task 2: Payment Pipeline Monitor

## Status: DONE

## Files Created
- `src/core/cushion/pipeline.py` — `PaymentPipelineMonitor` class
- `tests/unit/test_payment_pipeline.py` — 4 test cases

## Implementation Summary

`PaymentPipelineMonitor` takes a rules dict and provides:

- **`check_pipeline(accounts, snapshots)`** — Accepts plain dicts (not ORM objects) for accounts and snapshots, making it easy to test. Scans for Barclays/Chase accounts by name, retrieves latest balance via `_get_latest_balance`, computes headroom, determines tri-status (green/yellow/red), and generates alert messages.
- **`_get_latest_balance(account_id, snapshots)`** — Filters snapshots by account_id, returns the balance from the most recent date.

### Status Logic
- **green**: Barclays balance >= minimum (no alerts)
- **yellow**: Barclays below minimum, but Chase has enough buffer to top up (2 alerts)
- **red**: Barclays below minimum AND Chase cannot cover the shortfall (2 alerts)

### Rules Config
Reads from `rules["cushion"]["gbp"]` with defaults: `barclays_min=300`, `chase_buffer=500`.

## Test Summary

| Test | What it covers |
|------|---------------|
| `test_pipeline_healthy_balances` | Both accounts well above thresholds → green, no alerts |
| `test_pipeline_low_barclays_with_chase_topup` | Barclays low but Chase can cover → yellow, 2 alerts |
| `test_pipeline_low_barclays_no_chase_support` | Both low → red, 2 alerts with "cannot top up" |
| `test_pipeline_missing_account` | Missing Chase entirely → red, 2 alerts |

**Result**: 4/4 passed, 137/137 full suite, ruff clean.
