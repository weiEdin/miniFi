# Phase 6: Historical Data Backfill (历史数据回填)

## Why

Phases 2-5 provide current-state snapshots. Phase 6 enables historical analysis by batch-importing past statements to build net worth trend curves.

The user needs to see: how has my net worth changed over time? What were the key inflection points?

## What Changes

- **Batch Import**: Process multiple historical statements in one run
- **Net Worth Curves**: Time series of total net worth and domain breakdowns
- **Trend Analysis**: Month-over-month changes, key milestones
- **CLI Commands**: `minifi import --dir <path>`, `minifi trend`

## Capabilities

### New Capabilities
- `batch-import` — Bulk historical statement processing
- `net-worth-curves` — Time series generation
- `trend-analysis` — Change detection and milestones

## Impact

- **Code**: Batch import runner, trend analysis module
- **Tests**: Unit tests for batch processing, trend calculations
- **Dependencies**: No new dependencies (reuses Phase 2 parsers)
