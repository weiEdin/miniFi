# Phase 4 — Task 3: Monthly CFO Report

## Status: DONE

## Commit
- `8303292` — feat(reports): add MonthlyCFOReport for phase 4

## What Was Built

Created `src/reports/monthly_cfo.py` with the `MonthlyCFOReport` class that generates a formal monthly CFO memo in markdown format.

### Report Sections
1. **Header** — Month/year period identifier
2. **Net Worth Summary** — Aggregated totals by currency from snapshots
3. **Domain Breakdown** — Assets grouped by domain (China Living, UK Operations, UK Investments, etc.)
4. **China Living Status** — RMB balance totals for China Living domain
5. **UK Operations Status** — UK Operations account balances
6. **Property Performance** — Property valuations, rent, mortgage, equity (if data provided)
7. **Data Quality** — Account coverage stats and confidence assessment
8. **Action Items** — 3 standard monthly action items

### Implementation Details
- Follows same pattern as `WeeklyCheckReport` (section-based, join non-empty)
- Handles empty/minimal data gracefully
- Property performance is optional (returns "no data" message when absent)
- Data quality confidence tiers: LOW (<50%), MEDIUM (50-80%), HIGH (≥80%)

## Test Summary

**3 tests passing:**
- `test_generate_report_with_data` — Full report with 3 domains, property data, snapshots
- `test_generate_report_minimal_data` — Empty accounts/assets/snapshots
- `test_report_contains_all_sections` — Verifies all required section headings present

**Full suite:** 115 tests passing, ruff clean

## Report File Path
`.superpowers/sdd/phase4-task3-report.md`
