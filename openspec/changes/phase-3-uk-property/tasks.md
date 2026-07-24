# Phase 3: UK Investment Property Tasks

## 1. Property Models

- [x] 1.1 Add PropertyValuation model to src/core/models.py
- [x] 1.2 Add RentalTransaction model to src/core/models.py
- [x] 1.3 Create Alembic migration for new tables
- [x] 1.4 Create tests/unit/test_property_models.py
- [x] 1.5 Run tests and verify models work

## 2. Property Config

- [x] 2.1 Add property_config field to accounts.yaml schema
- [x] 2.2 Update Pydantic schema for property accounts
- [x] 2.3 Create tests/unit/test_property_config.py
- [x] 2.4 Run tests and verify config loading

## 3. Property Write Layer

- [x] 3.1 Add write_property_valuation() to WriteLayer
- [x] 3.2 Add write_rental_transaction() to WriteLayer
- [x] 3.3 Create tests/unit/test_property_write.py
- [x] 3.4 Run tests and verify 4 tests pass

## 4. Yield Calculator

- [x] 4.1 Create src/core/property/yield_calculator.py
- [x] 4.2 Implement gross_yield(), net_yield(), cash_on_cash_return()
- [x] 4.3 Implement ltv(), interest_coverage()
- [x] 4.4 Create tests/unit/test_yield_calculator.py
- [x] 4.5 Run tests and verify 5 tests pass

## 5. P&L Generator

- [x] 5.1 Create src/core/property/pnl.py
- [x] 5.2 Implement PropertyPnL.generate()
- [x] 5.3 Create tests/unit/test_property_pnl.py
- [x] 5.4 Run tests and verify 2 tests pass

## 6. Property CLI Commands

- [x] 6.1 Create src/cli/property.py with property group
- [x] 6.2 Implement minifi property add
- [x] 6.3 Implement minifi property list
- [x] 6.4 Implement minifi property tx
- [x] 6.5 Implement minifi property pnl
- [x] 6.6 Register commands in main.py
- [x] 6.7 Create tests/unit/test_property_cli.py
- [x] 6.8 Run tests and verify 5 tests pass

## 7. Integration Test

- [x] 7.1 Create tests/integration/test_property_pipeline.py
- [x] 7.2 Test full flow: add property → valuation → transactions → P&L
- [x] 7.3 Run test and verify 1 test passes

## 8. Final Verification

- [x] 8.1 Run all unit tests
- [x] 8.2 Run integration tests
- [x] 8.3 Run ruff check
- [x] 8.4 Verify all tests pass
