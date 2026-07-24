# Phase 2: Balance Sheet Construction (资产负债表构建)

## Why

Phase 1 established the data infrastructure (models, config, registries) but has no real data. Phase 2 enables users to build a trusted financial panorama by importing asset data. 

Current approach: **Manual input first** — users enter balances directly via CLI. This validates the data model and analysis pipeline before adding parser complexity.

The parser architecture is designed but not implemented yet. Each account's `parser_id` field is ready for future parsers (CSV, PDF, IBKR API).

## What Changes

- **Manual Input CLI**: `minifi add-asset` command to manually enter account balances
- **Balance Snapshots**: Store point-in-time balances with confidence levels
- **File Detector**: Infrastructure for future file format detection (placeholder)
- **Parser Architecture**: Base classes and registries ready for future parsers
- **Write Layer**: Unified data write with deduplication and audit trail

## Capabilities

### New Capabilities
- `manual-input` — CLI for manual balance entry
- `write-layer` — Unified data write with deduplication
- `parser-architecture` — Extensible parser base classes (ready for future)

### Modified Capabilities
- `file-detector` — Placeholder infrastructure for file detection

## Impact

- **Code**: New CLI commands, write layer module
- **Config**: No new config files
- **Tests**: Unit tests for manual input, write layer, integration test
- **Dependencies**: No new dependencies
