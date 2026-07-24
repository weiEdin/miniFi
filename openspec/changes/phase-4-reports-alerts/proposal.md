# Phase 4: Reports & Alerts System (报告与提醒系统)

## Why

Phases 2-3 built the data foundation (balance snapshots, property module). Phase 4 turns that data into actionable outputs: weekly check summaries, monthly CFO reports, and event-driven alerts.

The user needs to quickly see what needs attention, what's changed, and what actions to take — without manually querying the database.

## What Changes

- **Weekly Check Report**: Lightweight summary of accounts needing update, cash positions, anomalies, upcoming obligations
- **Monthly CFO Report**: Formal memo with net worth, domain breakdown, property performance, concentration, data quality
- **Event Alerts**: Threshold-based triggers for low balance, stale accounts, large changes, upcoming payments
- **Report Output**: Markdown format (extensible to PDF later)

## Capabilities

### New Capabilities
- `weekly-check` — Lightweight weekly summary report
- `monthly-cfo` — Formal monthly CFO memo
- `event-alerts` — Threshold-based alert generation
- `report-renderer` — Markdown report formatting

### Modified Capabilities
- `rule-engine` — Extended with alert threshold rules

## Impact

- **Code**: New report generators, alert engine, CLI commands
- **Config**: Alert thresholds in rules.yaml
- **Tests**: Unit tests for each report type, alert triggers; integration test
- **Dependencies**: No new dependencies
