# Delta for Write Layer

## ADDED Requirements

### Requirement: Write Asset Snapshot
The system SHALL provide a `WriteLayer.write_asset_snapshot()` method that:
- Creates or updates an Asset record
- Creates a new AssetSnapshot record
- Returns the snapshot ID

#### Scenario: Write snapshot for new asset
- **GIVEN** no asset exists with id "acct_cmb_cash_Main"
- **WHEN** `write_asset_snapshot("acct_cmb", "cash", "Main", "CNY", 100000)` is called
- **THEN** new Asset and AssetSnapshot records are created

#### Scenario: Write snapshot for existing asset
- **GIVEN** asset "acct_cmb_cash_Main" exists with value 100000
- **WHEN** `write_asset_snapshot("acct_cmb", "cash", "Main", "CNY", 120000)` is called
- **THEN** asset market_value is updated to 120000 and new snapshot is created

### Requirement: Deduplication
The system SHALL prevent duplicate snapshots by checking:
- Same asset_id
- Same date
- Same source_file_hash (if provided)

#### Scenario: Duplicate snapshot prevention
- **GIVEN** a snapshot exists for asset "X" on date "2026-01-01" with hash "abc"
- **WHEN** writing another snapshot with same asset_id, date, and hash
- **THEN** the new snapshot is rejected (or existing is updated)

### Requirement: Audit Trail
The system SHALL record:
- `source_file`: Original file path (if applicable)
- `source_file_hash`: SHA256 hash of source file
- `last_updated`: Timestamp of last update
- `confidence`: Confidence level of the data

#### Scenario: Track source file
- **GIVEN** an asset imported from file "raw/barclays/jan.csv"
- **WHEN** snapshot is written
- **THEN** source_file and source_file_hash are recorded

### Requirement: Validation
The system SHALL validate:
- Account ID exists in accounts.yaml
- Currency is valid 3-letter code
- Market value is non-negative

#### Scenario: Invalid account validation
- **GIVEN** account "unknown" does not exist
- **WHEN** `write_asset_snapshot("unknown", ...)` is called
- **THEN** ValueError is raised with message about invalid account
