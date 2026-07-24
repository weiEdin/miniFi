# Phase 5: Safety Cushion & Cashflow Engine (安全垫与现金流引擎)

## Why

Phases 2-4 built data entry and reporting. Phase 5 adds the core financial health logic: monitoring safety cushions across currencies and tracking the UK payment pipeline.

The user needs to know: "Am I safe?" — in both RMB (China living) and GBP (UK operations) worlds, independently.

## What Changes

- **RMB Safety Cushion**: Track months of living expenses covered by RMB cash
- **GBP Payment Pipeline**: Monitor Barclays as payment hub, Chase as liquidity buffer
- **Cashflow Tiers**: T+0, 7-day, 30-day, low-risk liquid, high-volatility liquid
- **Stress Tests**: What-if scenarios for currency moves and void periods
- **CLI Commands**: `minifi cushion`, `minifi pipeline`

## Capabilities

### New Capabilities
- `safety-cushion` — Multi-currency safety cushion calculation
- `payment-pipeline` — UK payment pipeline monitoring
- `cashflow-tiers` — Liquidity tier classification
- `stress-test` — What-if scenario analysis

## Impact

- **Code**: New cushion module, pipeline monitor, CLI commands
- **Config**: Cushion thresholds in rules.yaml
- **Tests**: Unit tests for each calculation; integration test
- **Dependencies**: No new dependencies
