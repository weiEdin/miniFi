# Task 4.2: Integrate RuleEngine with other analyzers

## What I implemented

Integrated the RuleEngine with three remaining analyzers so they use dynamic thresholds from config files, following the same pattern established in Task 4.1 (LiquidityAnalyzer).

### Files modified

1. **`config/rules.yaml`** — Added rule definitions for `debt` and `concentration` dimensions:
   - `debt_green` (default: 30%)
   - `debt_yellow` (default: 50%)
   - `concentration_green` (default: 30%)
   - `concentration_yellow` (default: 75%)

2. **`src/plugins/analyzers/staleness.py`** — Reads `staleness_days` from RuleEngine (default: 14)

3. **`src/plugins/analyzers/debt.py`** — Reads `debt_green` and `debt_yellow` from RuleEngine (defaults: 30%, 50%)

4. **`src/plugins/analyzers/concentration.py`** — Reads `concentration_green` and `concentration_yellow` from RuleEngine (defaults: 30%, 75%)

5. **`tests/unit/test_analyzer_rules.py`** — 9 tests across 3 test classes

### Pattern used

All three analyzers follow the LiquidityAnalyzer pattern:
- Set default thresholds at start of `analyze()`
- Check `hasattr(snapshot, "rule_engine") and snapshot.rule_engine`
- Try `snapshot.rule_engine.get("rule_id")` with `except ValueError` fallback
- Use dynamic thresholds in status logic

## Test results

```
tests/unit/test_analyzer_rules.py — 9/9 passing
Full suite (excluding API tests with pre-existing python-multipart issue) — 217/217 passing
```

### TDD Evidence

**RED:** 3 tests failing (staleness rule engine, debt rule engine, concentration rule engine) — analyzers ignored RuleEngine thresholds
**GREEN:** All 9 tests passing after implementation

## Self-review

- **Completeness:** All three analyzers integrated, all required tests written, rule definitions added to config
- **Quality:** Follows exact same pattern as LiquidityAnalyzer (Task 4.1), clean and consistent
- **Discipline:** No overbuilding — only added what was needed
- **Testing:** Tests verify both default behavior (no rule_engine) and custom threshold behavior (with rule_engine)
