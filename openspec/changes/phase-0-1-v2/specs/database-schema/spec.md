# Delta for Database Schema

## ADDED Requirements

### Requirement: Account Table
The system SHALL store account information in an `accounts` table with the following fields:
- `id` (TEXT PRIMARY KEY)
- `name` (TEXT NOT NULL)
- `institution` (TEXT)
- `country` (TEXT)
- `account_type` (TEXT NOT NULL) - one of: current, savings, brokerage, credit_card, investment, deposit, property
- `currency` (TEXT NOT NULL)
- `domain` (TEXT)
- `role` (TEXT)
- `asset_type` (TEXT)
- `owner` (TEXT DEFAULT 'wei')
- `created_at` (TEXT NOT NULL)
- `updated_at` (TEXT)

#### Scenario: Create account
- **GIVEN** a valid account configuration
- **WHEN** the account is inserted into the database
- **THEN** the account is stored with all provided fields

#### Scenario: Account owner default
- **GIVEN** an account without an explicit owner
- **WHEN** the account is inserted
- **THEN** the owner field defaults to 'wei'

### Requirement: Asset Table
The system SHALL store asset information in an `assets` table with the following fields:
- `id` (TEXT PRIMARY KEY)
- `account_id` (TEXT NOT NULL, FK to accounts.id)
- `asset_type` (TEXT NOT NULL)
- `name` (TEXT NOT NULL)
- `currency` (TEXT NOT NULL)
- `country` (TEXT)
- `domain` (TEXT)
- `liquidity_tier` (TEXT)
- `quantity` (REAL DEFAULT 1.0)
- `unit_price` (REAL)
- `market_value` (REAL)
- `confidence` (TEXT DEFAULT 'confirmed')
- `last_updated` (TEXT)
- `source_file` (TEXT)
- `attributes` (TEXT DEFAULT '{}')
- UNIQUE constraint on (account_id, asset_type, name)

#### Scenario: Create asset
- **GIVEN** a valid asset configuration
- **WHEN** the asset is inserted into the database
- **THEN** the asset is stored with all provided fields

#### Scenario: Unique asset constraint
- **GIVEN** an existing asset with (account_id='acct_001', asset_type='cash', name='Main')
- **WHEN** inserting another asset with the same (account_id, asset_type, name)
- **THEN** a UNIQUE constraint violation occurs

### Requirement: Asset Snapshot Table
The system SHALL store asset snapshots in an `asset_snapshots` table with:
- `id` (INTEGER PRIMARY KEY AUTOINCREMENT)
- `asset_id` (TEXT NOT NULL, FK to assets.id)
- `date` (TEXT NOT NULL)
- `quantity` (REAL)
- `unit_price` (REAL)
- `market_value` (REAL)
- `currency` (TEXT NOT NULL)
- `event_data` (TEXT DEFAULT '{}')
- `confidence` (TEXT DEFAULT 'confirmed')
- `source_file` (TEXT)
- `source_file_hash` (TEXT)
- UNIQUE constraint on (asset_id, date, source_file_hash)

#### Scenario: Create snapshot
- **GIVEN** a valid asset snapshot
- **WHEN** the snapshot is inserted
- **THEN** the snapshot is stored with all provided fields

### Requirement: FxRate Table
The system SHALL store exchange rates in an `fx_rates` table with:
- `id` (INTEGER PRIMARY KEY AUTOINCREMENT)
- `date` (TEXT NOT NULL)
- `from_currency` (TEXT NOT NULL)
- `to_currency` (TEXT NOT NULL)
- `rate` (REAL NOT NULL)
- UNIQUE constraint on (date, from_currency, to_currency)

#### Scenario: Store exchange rate
- **GIVEN** an exchange rate for GBP to CNY on a specific date
- **WHEN** the rate is inserted
- **THEN** the rate is stored and can be retrieved

### Requirement: Document Table
The system SHALL track imported documents in a `documents` table with:
- `id` (TEXT PRIMARY KEY)
- `account_id` (TEXT, FK to accounts.id)
- `file_path` (TEXT NOT NULL)
- `file_type` (TEXT NOT NULL)
- `statement_period` (TEXT)
- `import_date` (TEXT NOT NULL)
- `parser` (TEXT NOT NULL)
- `confidence` (REAL)
- `review_status` (TEXT DEFAULT 'pending')

#### Scenario: Track imported document
- **GIVEN** a PDF statement from Barclays
- **WHEN** the document is imported
- **THEN** a document record is created with file path and parser information

### Requirement: SourceRecord Table
The system SHALL store parsed records in a `source_records` table with:
- `id` (INTEGER PRIMARY KEY AUTOINCREMENT)
- `document_id` (TEXT NOT NULL, FK to documents.id)
- `source_type` (TEXT NOT NULL)
- `raw_json` (TEXT NOT NULL)
- `confidence` (REAL)
- `review_status` (TEXT DEFAULT 'pending')

#### Scenario: Store parsed record
- **GIVEN** a parsed transaction from a CSV file
- **WHEN** the record is stored
- **THEN** the raw JSON is preserved with confidence score

### Requirement: ActionLog Table
The system SHALL track user feedback in an `action_log` table with:
- `id` (INTEGER PRIMARY KEY AUTOINCREMENT)
- `date` (TEXT NOT NULL)
- `category` (TEXT NOT NULL) - one of: transfer, rebalance, alert_response
- `subcategory` (TEXT) - one of: internal_transfer, fx_transfer, investment
- `account_id` (TEXT, FK to accounts.id)
- `amount` (REAL)
- `currency` (TEXT)
- `description` (TEXT)
- `related_asset_ids` (TEXT) - JSON array
- `confidence` (REAL DEFAULT 1.0)
- `source` (TEXT DEFAULT 'manual') - one of: manual, auto_detected
- `status` (TEXT DEFAULT 'pending') - one of: pending, completed, expired

#### Scenario: Log internal transfer
- **GIVEN** a user confirms a transfer between accounts
- **WHEN** the transfer is logged
- **THEN** a record is created with category='transfer', subcategory='internal_transfer'

### Requirement: Alembic Migrations
The system SHALL use Alembic for database schema migrations. The initial migration SHALL create all tables defined above.

#### Scenario: Run initial migration
- **GIVEN** a fresh database
- **WHEN** `alembic upgrade head` is executed
- **THEN** all tables are created with the correct schema
