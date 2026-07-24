# Phase 3: UK Investment Property Module (英国投资房模块)

## Why

Phase 2 established manual asset input and balance snapshots. Phase 3 adds the UK investment property domain — tracking property valuations, rental income/expenses, and calculating real yields.

The user has UK rental property that needs tracking: valuation updates, rental P&L, mortgage interest, void periods, and yield metrics. This data feeds into the Phase 4 reports and Phase 5 cashflow analysis.

## What Changes

- **Property Valuations**: Manual entry/update of property market value
- **Rental Transactions**: Record income (rent) and expenses (maintenance, agent fees, insurance, ground rent, mortgage interest)
- **Yield Calculators**: Gross yield, net yield, cash-on-cash return, LTV, interest coverage ratio
- **Mini P&L**: Monthly/annual property profit & loss statement
- **CLI Commands**: `minifi property add`, `minifi property list`, `minifi property transaction`, `minifi property p&l`

## Capabilities

### New Capabilities
- `property-valuation` — Manual property valuation entry
- `rental-transactions` — Income/expense recording per property
- `yield-calculator` — Yield and return metrics
- `property-pnl` — Mini P&L statement generation

### Modified Capabilities
- `write-layer` — Extended to handle property valuations and rental transactions

## Impact

- **Code**: New models (PropertyValuation, RentalTransaction), new CLI commands, yield calculator module
- **Config**: Properties defined in accounts.yaml with property-specific fields
- **Tests**: Unit tests for valuations, transactions, yields, P&L; integration test for full property flow
- **Dependencies**: No new dependencies
