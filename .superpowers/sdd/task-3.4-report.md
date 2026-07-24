# Task 3.4: Create account assets and snapshots endpoints

## What I implemented

Two new endpoints added to `src/api/routes/accounts.py`:

- `GET /api/accounts/{account_id}/assets` — Returns all assets belonging to an account
- `GET /api/accounts/{account_id}/snapshots` — Returns asset snapshots for an account, with an optional `days` query parameter (default: 30)

Both endpoints follow the existing code patterns (using `get_session()`, list comprehension for serialization, same dict-key style as `_account_to_dict`).

## TDD Evidence

### RED
```
tests/api/test_account_assets.py::test_get_account_assets FAILED      - assert 404 == 200
tests/api/test_account_assets.py::test_get_account_assets_empty FAILED
tests/api/test_account_assets.py::test_get_account_assets_not_found FAILED
tests/api/test_account_assets.py::test_get_account_snapshots FAILED   - assert 404 == 200
tests/api/test_account_assets.py::test_get_account_snapshots_empty FAILED
tests/api/test_account_assets.py::test_get_account_snapshots_with_days_filter FAILED
======================== 6 failed, 12 warnings in 0.38s =========================
```
All 6 tests failed with 404 as expected — endpoints did not exist yet.

### GREEN
```
tests/api/test_account_assets.py::test_get_account_assets PASSED
tests/api/test_account_assets.py::test_get_account_assets_empty PASSED
tests/api/test_account_assets.py::test_get_account_assets_not_found PASSED
tests/api/test_account_assets.py::test_get_account_snapshots PASSED
tests/api/test_account_assets.py::test_get_account_snapshots_empty PASSED
tests/api/test_account_assets.py::test_get_account_snapshots_with_days_filter PASSED
======================== 6 passed, 12 warnings in 0.30s =========================
```
All 6 tests pass after implementation.

### Full suite
```
====================== 363 passed, 110 warnings in 2.10s =======================
```

## Files changed

- `src/api/routes/accounts.py` — Added `get_account_assets` and `get_account_snapshots` endpoints
- `tests/api/test_account_assets.py` — New test file with 6 tests

## Test results

6/6 passing, full suite 363/363 passing. Output clean (only FastAPI deprecation warnings about `on_event`).

## Self-review findings

- Snapshot date in test seed needed to use `datetime.now()` instead of a fixed date to avoid the 30-day filter window excluding test data (fixed during GREEN phase).
- No concerns about correctness or overbuilding. Code follows existing patterns closely.
