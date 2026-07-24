# Delta for Manual Input

## ADDED Requirements

### Requirement: Add Asset Command
The system SHALL provide a `minifi add-asset` CLI command that accepts:
- `--account` (required): Account ID from accounts.yaml
- `--name` (required): Asset name
- `--type` (required): Asset type (cash, brokerage, etc)
- `--currency` (required): Currency code (CNY, GBP, USD)
- `--value` (required): Market value as float
- `--confidence` (optional, default: "estimated"): Confidence level

#### Scenario: Add new asset
- **GIVEN** account "acct_cmb" exists in accounts.yaml
- **WHEN** user runs `minifi add-asset --account acct_cmb --name "Main" --type cash --currency CNY --value 100000`
- **THEN** asset is created in database with today's date snapshot

#### Scenario: Update existing asset
- **GIVEN** asset "acct_cmb_cash_Main" already exists
- **WHEN** user runs `minifi add-asset --account acct_cmb --name "Main" --type cash --currency CNY --value 120000`
- **THEN** asset market_value is updated and new snapshot is created

#### Scenario: Invalid account
- **GIVEN** account "acct_unknown" does not exist in accounts.yaml
- **WHEN** user runs `minifi add-asset --account acct_unknown ...`
- **THEN** error is displayed: "Account 'acct_unknown' not found in accounts.yaml"

### Requirement: List Assets Command
The system SHALL provide a `minifi list-assets` CLI command that:
- Shows all assets, or filters by `--account`
- Displays: account, name, type, currency, value, confidence, last updated

#### Scenario: List all assets
- **GIVEN** multiple assets exist across accounts
- **WHEN** user runs `minifi list-assets`
- **THEN** all assets are displayed in a table format

#### Scenario: List assets for specific account
- **GIVEN** assets exist for account "acct_cmb"
- **WHEN** user runs `minifi list-assets --account acct_cmb`
- **THEN** only assets for "acct_cmb" are displayed

### Requirement: Balances Overview Command
The system SHALL provide a `minifi balances` CLI command that:
- Shows summary of all account balances
- Groups by currency
- Displays total in base currency (CNY) using latest FX rates

#### Scenario: Show balances summary
- **GIVEN** assets in GBP, USD, and CNY accounts
- **WHEN** user runs `minifi balances`
- **THEN** summary shows totals per currency and CNY equivalent

### Requirement: Confidence Levels
The system SHALL support the following confidence levels:
- `confirmed` — from statement/CSV/API
- `estimated` — manual input, 30 days valid
- `rough` — approximate amount
- `expired` — past update cycle
- `unconfirmed` — system inferred

#### Scenario: Default confidence
- **GIVEN** user does not specify confidence
- **WHEN** asset is created
- **THEN** confidence defaults to "estimated"
