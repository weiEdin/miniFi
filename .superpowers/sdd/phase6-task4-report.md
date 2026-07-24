# Phase 6 Task 4: Backfill CLI Commands

## Status: DONE

## Summary

Created `src/cli/backfill.py` with two Click commands and registered them in `src/cli/main.py`.

### Commands

1. **`minifi import --dir <path>`** — Batch import historical statements
   - Uses `BatchImportRunner.import_directory()` 
   - Reports files processed/imported/skipped/errors and total records

2. **`minifi trend --start <date> --end <date>`** — Show net worth trend
   - Queries `AssetSnapshot` and `FxRate` from DB
   - Materializes snapshots via lightweight `_Snap` dataclass (avoids detached session issues)
   - Uses `NetWorthCurves` for daily/monthly generation
   - Uses `TrendAnalyzer` for period analysis, drawdown, and milestones

### Files Created/Modified
- **Created:** `src/cli/backfill.py` (89 lines)
- **Created:** `tests/unit/test_backfill_cli.py` (60 lines)
- **Modified:** `src/cli/main.py` (added imports + 2 `add_command` calls)

## Commits
- `5444682` — feat(cli): add backfill import and trend commands (phase 6 task 4)

## Test Summary
- **New tests:** 4/4 passed
- **Full suite:** 167/167 passed
- **Ruff:** All checks passed
