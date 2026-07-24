# Phase 5, Task 1: Safety Cushion Calculator

## Status: DONE

## Files Created
- `src/core/cushion/__init__.py` — empty package init
- `src/core/cushion/calculator.py` — SafetyCushionCalculator class

## Files Modified
- `config/rules.yaml` — added `cushion` section with RMB and GBP rules

## Files Created (Tests)
- `tests/unit/test_safety_cushion.py` — 10 tests

## Implementation

### SafetyCushionCalculator

Two calculation methods:

**`calculate_rmb(cash_balances, monthly_expenses)`** — Sums RMB cash balances, divides by monthly expenses to get months covered. Compares against target (default 6 months). Returns gap and status (green/red).

**`calculate_gbp(barclays_balance, chase_balance)`** — Checks Barclays against minimum threshold. Determines if Chase has enough buffer to top up Barclays. Returns headroom, can_top_up flag, and status.

Both methods accept a `rules` dict (parsed from `config/rules.yaml`) and use sensible defaults when rules are missing.

### Config Changes

Added to `config/rules.yaml`:
```yaml
cushion:
  rmb:
    monthly_expenses: 15000
    target_months: 6
  gbp:
    barclays_min: 300
    chase_buffer: 500
```

## Test Summary

10 tests, all passing:
- RMB green scenario (sufficient cushion)
- RMB red scenario (insufficient cushion)
- RMB multiple accounts
- RMB zero balances
- RMB zero expenses (edge case)
- GBP green scenario (Barclays above minimum)
- GBP red scenario (Barclays below, Chase can top up)
- GBP red with insufficient Chase buffer
- GBP zero balances
- Default rules fallback

## Verification

- `python3 -m pytest tests/unit/test_safety_cushion.py -v` — 10/10 passed
- `python3 -m pytest --tb=short -q` — 133/133 passed (full suite)
- `python3 -m ruff check src/` — All checks passed
