# Phase 2: Balance Sheet Construction Tasks

## 1. Write Layer

- [x] 1.1 Create src/core/write_layer.py with WriteLayer class
- [x] 1.2 Implement write_asset_snapshot() with deduplication
- [x] 1.3 Implement _hash_file() for future file tracking
- [x] 1.4 Create tests/unit/test_write_layer.py
- [x] 1.5 Run tests and verify 4 tests pass

## 2. Manual Asset CLI

- [x] 2.1 Create src/cli/add_asset.py with add_asset command
- [x] 2.2 Implement account validation (check accounts.yaml)
- [x] 2.3 Implement asset creation/update logic
- [x] 2.4 Create tests/unit/test_add_asset.py
- [x] 2.5 Run tests and verify 3 tests pass

## 3. List Assets CLI

- [x] 3.1 Create src/cli/list_assets.py with list_assets command
- [x] 3.2 Implement filtering by account
- [x] 3.3 Implement summary totals by currency
- [x] 3.4 Create tests/unit/test_list_assets.py
- [x] 3.5 Run tests and verify 2 tests pass

## 4. Balances Overview CLI

- [x] 4.1 Create src/cli/balances.py with balances command
- [x] 4.2 Implement multi-account summary view
- [x] 4.3 Implement currency conversion display
- [x] 4.4 Create tests/unit/test_balances.py
- [x] 4.5 Run tests and verify 2 tests pass

## 5. File Detector (Placeholder)

- [x] 5.1 Create src/plugins/ingestors/detector.py with FileDetector
- [x] 5.2 Implement detect() returning None (Phase 2)
- [x] 5.3 Create tests/unit/test_detector.py
- [x] 5.4 Run tests and verify 1 test passes

## 6. CLI Integration

- [x] 6.1 Update src/cli/main.py to register new commands
- [x] 6.2 Add add-asset, list-assets, balances commands
- [x] 6.3 Test CLI help output
- [x] 6.4 Create tests/unit/test_cli.py
- [x] 6.5 Run tests and verify 3 tests pass

## 7. Integration Test

- [x] 7.1 Create tests/integration/test_manual_pipeline.py
- [x] 7.2 Test full flow: add asset → list → snapshot
- [x] 7.3 Run test and verify 1 test passes

## 8. Final Verification

- [x] 8.1 Run all unit tests: pytest tests/unit/ -v
- [x] 8.2 Run integration tests: pytest tests/integration/ -v
- [x] 8.3 Run linter: ruff check src/
- [x] 8.4 Verify all tests pass
