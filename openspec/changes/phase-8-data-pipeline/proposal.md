# Phase 8: Data Pipeline Completion

## Summary

Complete the data pipeline foundation so the system can process real financial data. This phase adds FX rate fetching, YAML-to-DB synchronization, CSV parsing, file detection, and enhanced import commands.

## Motivation

Currently, the system has:
- Database models and write layer ✓
- Config loading with Pydantic validation ✓
- CLI commands for manual data entry ✓
- Placeholder parsers (always return empty) ✗
- No FX rate infrastructure ✗
- No YAML→DB sync ✗

Without real data ingestion, the system cannot function as designed. This phase bridges that gap.

## Scope

### In Scope
- Frankfurter API FX rate fetching and caching
- YAML accounts config → database sync
- CSV generic parser implementation
- File format detection logic
- Data directory structure creation
- Enhanced import commands (auto-detect, retry-failed)

### Out of Scope
- PDF parsing (Phase 12)
- IBKR API integration (Phase 12)
- Web UI import interface (Phase 11)

## Success Criteria

1. `minifi fx update` fetches and caches GBP/CNY rates from Frankfurter API
2. `minifi sync` upserts accounts.yaml into accounts table
3. CSV files can be parsed via csv_generic parser
4. `minifi import` auto-detects files in data/raw/
5. `minifi import --retry-failed` reprocesses failed files
6. All 193 existing tests continue to pass
7. ~20 new tests added for this phase