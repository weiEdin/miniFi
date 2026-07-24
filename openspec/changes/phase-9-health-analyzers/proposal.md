# Phase 9: Health Analyzers - Proposal

## Summary

Implement the six concrete health dimension analyzers that form the core value proposition of miniFi. These analyzers will calculate real health scores from actual financial data.

## Motivation

Currently, the system has:
- HealthScoreCalculator with weighted dimension scoring ✓
- FinancialSnapshot dataclass ✓
- AnalyzerBase ABC and PluginRegistry ✓
- Config files with dimension definitions ✓

But NO concrete analyzer implementations exist. The health score feature is mathematically complete but has nothing to feed it real data.

## Scope

### In Scope
- StalenessAnalyzer (data completeness)
- LiquidityAnalyzer (cashflow months)
- CashflowAnalyzer (income vs expense)
- DebtAnalyzer (debt ratio)
- ConcentrationAnalyzer (asset/currency concentration)
- ActionAnalyzer (pending items)
- FinancialSnapshot construction from DB
- Wire analyzers to HealthScoreCalculator

### Out of Scope
- Web UI health dashboard (Phase 11)
- Report integration (Phase 12)

## Success Criteria

1. All 6 analyzers registered via @register_analyzer decorator
2. Each analyzer returns DimensionScore with status (green/yellow/red) and value
3. FinancialSnapshot can be constructed from database records
4. HealthScoreCalculator produces accurate composite score with real data
5. All existing tests continue to pass
6. ~25 new tests added for this phase