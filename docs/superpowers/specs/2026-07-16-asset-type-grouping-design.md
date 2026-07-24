# Asset Type Grouping Design

**Date:** 2026-07-16
**Status:** Approved
**Author:** opencode

## Problem

The current Assets page uses a hardcoded `domain` field for tab grouping. This is inflexible:
- Adding new domains requires editing TypeScript code
- `domain` is a free-form string with no management UI
- The user has diverse account types (pension, insurance, brokerage) that don't fit the current domain model

## Solution

Replace domain-based grouping with **asset_type-based grouping**. Each Asset has an `asset_type` that describes what kind of value it represents. The frontend groups assets by their type's group category.

## Core Concepts

### Account (Source of Truth)
- Represents a financial institution/container (bank, broker, insurer)
- Has `account_type` describing the institution type
- All data entry happens at Account level

### Asset (Value Description)
- Represents something of value within an Account
- Has `asset_type` describing the value type
- Multiple Assets per Account are allowed
- Negative `market_value` indicates liabilities

### Asset Type (Grouping Mechanism)
- Defines the taxonomy for categorizing assets
- Each `asset_type` belongs to a `group` (cash, investment, property, insurance, liability)
- Frontend tabs are derived from groups

## Data Model

### Account Model (unchanged)
```python
class Account(Base):
    id: Column(String, primary_key=True)
    name: Column(String, nullable=False)
    institution: Column(String)
    country: Column(String)
    account_type: Column(String, nullable=False)  # current, savings, pension, insurance, property, brokerage, credit_card
    currency: Column(String, nullable=False)
    domain: Column(String)  # DEPRECATED - kept for backward compatibility, not used for grouping
    role: Column(String)
    asset_type: Column(String, nullable=False)
    owner: Column(String, default="wei")
    is_active: Column(Boolean, default=True, nullable=False)
    created_at: Column(String, nullable=False)
    updated_at: Column(String)
```

### Asset Model (unchanged)
```python
class Asset(Base):
    id = Column(String, primary_key=True)
    account_id = Column(String, ForeignKey("accounts.id"), nullable=False)
    asset_type = Column(String, nullable=False)  # cash, fund, equity, etf, bond, property_value, insurance_value, pension_total, brokerage_total, mortgage, credit_card_balance
    name = Column(String, nullable=False)
    currency = Column(String, nullable=False)
    market_value = Column(Float)  # Negative = liability
    # ... other fields unchanged
```

### Asset Type Config (new)
```yaml
# config/asset_types.yaml
asset_types:
  cash:
    name: Cash
    group: cash
    description: Cash deposits
  fund:
    name: Fund
    group: investment
    description: Mutual funds
  equity:
    name: Equity
    group: investment
    description: Stocks
  etf:
    name: ETF
    group: investment
    description: Exchange-traded funds
  bond:
    name: Bond
    group: investment
    description: Bonds
  property_value:
    name: Property Value
    group: property
    description: Real estate value
  insurance_value:
    name: Insurance Value
    group: insurance
    description: Insurance cash value
  pension_total:
    name: Pension Total
    group: investment
    description: Pension total value
  brokerage_total:
    name: Brokerage Total
    group: investment
    description: Brokerage account total
  mortgage:
    name: Mortgage
    group: liability
    description: Mortgage balance
    negative: true
  credit_card_balance:
    name: Credit Card Balance
    group: liability
    description: Credit card debt
    negative: true

groups:
  cash:
    name: Cash
    icon: banknote
    order: 1
  investment:
    name: Investments
    icon: trending-up
    order: 2
  property:
    name: Property
    icon: home
    order: 3
  insurance:
    name: Insurance
    icon: shield
    order: 4
  liability:
    name: Liabilities
    icon: credit-card
    order: 5
```

## Data Flow

```
User creates Account
  ↓
Account.account_type = "current" (describes institution)
  ↓
User adds Asset to Account
  ↓
Asset.asset_type = "cash" (describes value type)
  ↓
Frontend loads asset_types config
  ↓
Frontend groups assets by asset_type.group
  ↓
Cash Group: [Barclays cash, Chase cash, CMB cash]
Investment Group: [IBKR brokerage_total, Pension pension_total]
Property Group: [Property property_value, Property mortgage]
```

## Account Type → Asset Type Mapping

| account_type | Typical asset_type | Notes |
|---|---|---|
| current | cash | Bank current account |
| savings | cash | Savings account |
| pension | pension_total or fund, equity | Pension with total or individual holdings |
| insurance | insurance_value | Cash value insurance |
| property | property_value + mortgage | Property with loan |
| brokerage | brokerage_total or equity, etf | Brokerage with total or individual holdings |
| credit_card | credit_card_balance | Credit card debt |

## Frontend Changes

### Assets Page
- Replace hardcoded `domainTabs` with dynamic groups from config
- Each tab shows assets matching that group's asset_types
- Total per group calculated by summing matching assets' market_value

### AddAssetDialog / EditAssetDialog
- Replace hardcoded dropdown options with config-driven list
- Filter options by what's valid for the account_type (optional)

### ManualEntry
- Same as above - config-driven asset_type options

## Backend Changes

### New Config File
- `config/asset_types.yaml` - Asset type taxonomy

### API Changes
- `GET /api/asset-types` - Returns asset type config (new endpoint)
- Existing endpoints unchanged (asset_type already returned)

### Schema Changes
- Add `AssetType` enum to `schemas.py` (optional, for validation)
- Extend `AccountType` enum with `pension`, `insurance`, `brokerage`

## Migration Path

1. No database schema changes needed (asset_type is already a String field)
2. Add `config/asset_types.yaml`
3. Add `GET /api/asset-types` endpoint
4. Update frontend to use config-driven grouping
5. Deprecate `domain` field (keep in DB, remove from UI)

## What We're NOT Changing

- Account model structure
- Asset model structure
- Asset ID format (`{account_id}_{asset_type}_{name}`)
- Analyzer logic (liquidity.py uses asset_type="cash" - preserved)
- Snapshot builder
- Report generation (will need separate update if domain grouping is removed)

## Open Questions

1. Should we add a `domain` management UI or just deprecate it?
2. Should the asset_type dropdown filter by account_type (e.g., pension accounts only show pension-related types)?
3. Should we add validation to prevent invalid asset_type values?
