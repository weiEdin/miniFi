# IBKR Synchronizer Plugin Design

## Overview

A plugin-based synchronizer that fetches position data from IBKR UK via the Flex Web Service API, parses the XML response, and updates the local database with accounts and positions.

## Architecture

```
Frontend (Settings Page) → Backend API → Plugin System → IBKR API → Database
```

- Extend existing plugin system with a new `synchronizer` type
- `src/plugins/synchronizers/` directory for synchronizer implementations
- `SynchronizerConfig` database table for configuration storage
- API routes for config CRUD and sync trigger
- Frontend settings page for managing synchronizers

## Data Model

### SynchronizerConfig Table

```python
class SynchronizerConfig(Base):
    __tablename__ = "synchronizer_config"

    id = Column(String, primary_key=True)          # e.g., "ibkr_uk_isa"
    name = Column(String, nullable=False)           # Display name
    provider = Column(String, nullable=False)       # "ibkr" (extensible)
    token = Column(String, nullable=False)          # Flex Token
    query_id = Column(String, nullable=False)       # Flex Query ID
    url = Column(String, nullable=False)            # API base URL
    account_id = Column(String, nullable=True)      # Associated account id
    is_active = Column(Boolean, default=True)
    last_sync_at = Column(String, nullable=True)    # Last sync timestamp
    last_sync_status = Column(String, nullable=True) # "success" / "error"
    last_sync_error = Column(Text, nullable=True)   # Error message
    created_at = Column(String, nullable=False)
    updated_at = Column(String, nullable=True)
```

## API Endpoints

```
GET    /api/synchronizers              # List all configs
GET    /api/synchronizers/{id}         # Get single config
POST   /api/synchronizers              # Create config
PUT    /api/synchronizers/{id}         # Update config
DELETE /api/synchronizers/{id}         # Delete config
POST   /api/synchronizers/{id}/sync    # Trigger sync
```

## IBKR Synchronizer Logic

### Two-Step API Flow

1. **SendRequest**: Send token + query_id → get ReferenceCode
2. **GetStatement**: Send ReferenceCode + token → get XML

### XML Parsing

```xml
<FlexStatement accountId="U24146016" toDate="20260717" ...>
  <AccountInformation accountId="U24146016" acctAlias="uk isa" currency="GBP" ... />
  <CashReport>
    <CashReportCurrency currency="GBP" endingCash="745.32" ... />
  </CashReport>
  <OpenPositions>
    <OpenPosition symbol="VUAG" description="VANG S&P500 USDA"
                 positionValue="7190.44" currency="GBP" assetCategory="STK" />
  </OpenPositions>
</FlexStatement>
```

### Mapping

- `accountId` → account number (matching key)
- `acctAlias` → account name
- `currency` from AccountInformation → account currency
- `OpenPosition` → positions (description → name, positionValue → value)
- `CashReportCurrency` → cash positions (currency + endingCash)
- `toDate` → position date

### Database Update

1. Match or create account by `accountId`
2. For each position:
   - If exists (match by account_id + name) → update PositionHistory
   - If not exists → create Position + PositionHistory
3. Delete unmatched positions under the account

## Frontend

### Settings > Synchronizers Page

- List all synchronizer configs with status
- Add/Edit/Delete configuration
- Sync button triggers `POST /api/synchronizers/{id}/sync`
- Show sync results (created/updated/deleted counts)

## Implementation Plan

1. Create SynchronizerConfig model + Alembic migration
2. Create plugin base class and IBKR synchronizer
3. Add backend API routes
4. Add frontend settings page
5. Test with real IBKR data
