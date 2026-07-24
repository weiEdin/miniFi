# Task 3.3: Create accounts API endpoints

## What was implemented

- Created `src/api/routes/accounts.py` with 5 endpoints: GET /api/accounts, GET /api/accounts/{id}, POST /api/accounts, PUT /api/accounts/{id}, DELETE /api/accounts/{id}
- Modified `src/api/app.py` to register the accounts router
- Created `tests/api/test_accounts.py` with 3 tests

## Test results

```
tests/api/test_accounts.py::test_get_accounts PASSED
tests/api/test_accounts.py::test_get_account_by_id PASSED
tests/api/test_accounts.py::test_create_account PASSED

3 passed, 6 warnings in 0.28s
```

Full suite: 356/356 passing, 0 failures.

## TDD Evidence

**RED:** Tests failed with `RuntimeError: Database not initialized` for GET endpoints and 404 for POST (no route registered yet).

**GREEN:** After implementation, all 3 tests pass.

## Files changed

| File | Action |
|------|--------|
| `src/api/routes/accounts.py` | Created — 5 endpoints with DB queries for GET, stubs for POST/PUT/DELETE |
| `src/api/app.py` | Modified — added `accounts_router` import and `include_router` call |
| `tests/api/test_accounts.py` | Created — 3 tests with autouse DB fixture and seeded data |

## Self-review findings

- Followed existing pattern from `test_assets_api.py` for DB fixture setup
- Extracted `_account_to_dict()` helper to avoid field repetition
- GET single account returns 404-style response for missing accounts
- POST/PUT/DELETE are stubs as specified in the task (TODOs for full implementation)
- No overbuilding — only what was in the spec
