# Task 3.5 Report: Create Assets CRUD Endpoints

## What I Implemented

Added POST, PUT, and DELETE endpoints for assets in `src/api/routes/assets.py`:

- **POST /api/assets** - Creates an asset via `WriteLayer.write_asset_snapshot`, returning `{status, asset_id}`
- **PUT /api/assets/{asset_id}** - Updates an asset's market_value, confidence, and last_updated fields. Returns 404 if not found.
- **DELETE /api/assets/{asset_id}** - Deletes an asset by ID. Returns 404 if not found.

## What I Tested

Created `tests/api/test_assets_crud.py` with:
- `test_create_asset` - Creates an asset and verifies 200 + `status: created`
- `test_update_asset` - Creates then updates an asset, verifies 200 + `status: updated`

Both tests use an `autouse` fixture that initializes a temporary DB and seeds the required `acct_barclays` account (matching the pattern in `test_accounts.py`).

## TDD Evidence

**RED**: `pytest tests/api/test_assets_crud.py -v` — both tests failed with 405 Method Not Allowed (POST) and 404 Not Found (PUT), confirming endpoints didn't exist yet.

**GREEN**: `pytest tests/api/test_assets_crud.py -v` — both tests pass after implementation.

## Full Suite

All 365 tests pass, output pristine (only deprecation warnings from `on_event`).

## Files Changed

- `src/api/routes/assets.py` — added 3 new endpoints + imports
- `tests/api/test_assets_crud.py` — new test file with 2 tests

## Self-Review

- Implemented exactly the 3 endpoints from the spec
- Followed existing codebase patterns (same style as `test_accounts.py` with DB fixture, same response format as `rule_types.py`)
- PUT and DELETE handle missing assets with 404
- No overbuilding, no unnecessary abstractions
- Code is clean and focused

## Commit

`bc5c613` feat: add assets CRUD endpoints (POST, PUT, DELETE)
