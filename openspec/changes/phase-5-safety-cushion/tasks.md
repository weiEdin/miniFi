# Phase 5: Safety Cushion & Cashflow Tasks

## 1. Safety Cushion Calculator

- [x] 1.1 Create src/core/cushion/calculator.py
- [x] 1.2 Implement RMB safety cushion calculation
- [x] 1.3 Add cushion rules to rules.yaml
- [x] 1.4 Create tests/unit/test_safety_cushion.py
- [x] 1.5 Run tests and verify 3 tests pass

## 2. Payment Pipeline Monitor

- [x] 2.1 Create src/core/cushion/pipeline.py
- [x] 2.2 Implement Barclays/Chase pipeline check
- [x] 2.3 Create tests/unit/test_payment_pipeline.py
- [x] 2.4 Run tests and verify 2 tests pass

## 3. Stress Test Module

- [x] 3.1 Create src/core/cushion/stress.py
- [x] 3.2 Implement currency shock test
- [x] 3.3 Implement void period test
- [x] 3.4 Create tests/unit/test_stress_test.py
- [x] 3.5 Run tests and verify 2 tests pass

## 4. Cushion CLI Commands

- [x] 4.1 Create src/cli/cushion.py with cushion and pipeline commands
- [x] 4.2 Implement minifi cushion
- [x] 4.3 Implement minifi pipeline
- [x] 4.4 Register commands in main.py
- [x] 4.5 Create tests/unit/test_cushion_cli.py
- [x] 4.6 Run tests and verify 2 tests pass

## 5. Integration Test

- [x] 5.1 Create tests/integration/test_cushion_pipeline.py
- [x] 5.2 Test full flow: data → cushion → pipeline → stress
- [x] 5.3 Run test and verify 1 test passes

## 6. Final Verification

- [x] 6.1 Run all unit tests
- [x] 6.2 Run integration tests
- [x] 6.3 Run ruff check
- [x] 6.4 Verify all tests pass
