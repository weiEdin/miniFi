# Task 4.1: Integrate RuleEngine with LiquidityAnalyzer

## Status: DONE

## What I implemented

Integrated the `RuleEngine` with `LiquidityAnalyzer` so it uses dynamic thresholds from YAML config files instead of hardcoded values.

### Changes:

1. **`src/core/snapshot.py`** - Added `rule_engine: RuleEngine | None = None` field to `FinancialSnapshot` dataclass. Used `TYPE_CHECKING` guard to avoid circular imports.

2. **`src/core/snapshot_builder.py`** - Modified `build_snapshot()` to instantiate `RuleEngine`, call `load_from_config()`, and pass it to `FinancialSnapshot`.

3. **`src/plugins/analyzers/liquidity.py`** - Modified `analyze()` to:
   - Check for `rule_engine` on snapshot
   - Fetch `green_months` and `yellow_months` from rule engine with fallback to defaults (6 and 3)
   - Use dynamic thresholds instead of hardcoded values

4. **`tests/unit/test_liquidity_analyzer_rules.py`** - Created 3 tests:
   - `test_liquidity_analyzer_default_thresholds` - verifies default behavior without rule engine
   - `test_liquidity_analyzer_uses_rule_engine` - verifies custom thresholds are applied (yellow)
   - `test_liquidity_analyzer_red_with_rule_engine` - verifies red status with custom thresholds

## TDD Evidence

**RED**: Ran `pytest tests/unit/test_liquidity_analyzer_rules.py -v` → 3 failed with `TypeError: FinancialSnapshot.__init__() got an unexpected keyword argument 'rule_engine'`

**GREEN**: After implementation, same command → 3 passed

## Test Results

Full test suite: 173/173 passing (pristine output, no warnings)

## Self-Review Findings

- All requirements implemented
- Tests verify behavior with and without rule engine
- Graceful fallback when rule engine is not present
- No overbuilding - followed existing patterns

## Commit

- `96acb1d` - feat: integrate RuleEngine with LiquidityAnalyzer
