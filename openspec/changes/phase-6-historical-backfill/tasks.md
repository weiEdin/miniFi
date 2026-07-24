# Phase 6: Historical Data Backfill Tasks

## 1. Batch Import Runner

- [x] 1.1 Create src/core/backfill/batch_import.py
- [x] 1.2 Implement directory scanning and file processing
- [x] 1.3 Create tests/unit/test_batch_import.py
- [x] 1.4 Run tests and verify 2 tests pass

## 2. Net Worth Curves

- [x] 2.1 Create src/core/backfill/curves.py
- [x] 2.2 Implement daily and monthly net worth generation
- [x] 2.3 Create tests/unit/test_net_worth_curves.py
- [x] 2.4 Run tests and verify 2 tests pass

## 3. Trend Analysis

- [x] 3.1 Create src/core/backfill/trends.py
- [x] 3.2 Implement trend calculations and milestones
- [x] 3.3 Create tests/unit/test_trend_analysis.py
- [x] 3.4 Run tests and verify 2 tests pass

## 4. Backfill CLI Commands

- [x] 4.1 Create src/cli/backfill.py with import and trend commands
- [x] 4.2 Implement minifi import
- [x] 4.3 Implement minifi trend
- [x] 4.4 Register commands in main.py
- [x] 4.5 Create tests/unit/test_backfill_cli.py
- [x] 4.6 Run tests and verify 2 tests pass

## 5. Integration Test

- [x] 5.1 Create tests/integration/test_backfill_pipeline.py
- [x] 5.2 Test full flow: import → curves → trends
- [x] 5.3 Run test and verify 1 test passes

## 6. Final Verification

- [x] 6.1 Run all unit tests
- [x] 6.2 Run integration tests
- [x] 6.3 Run ruff check
- [x] 6.4 Verify all tests pass
