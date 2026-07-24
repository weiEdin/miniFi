# Data Model Refactoring Design

**Date:** 2026-07-17
**Status:** Approved

## Overview

Refactor the data model from **Account → Asset** to **Asset (labels) → Account Types → Accounts**. Use YAML config files instead of database tables for now.

## Data Model

### 1. Asset Types (Labels)

7 labels, no groups:

| Key | Name | Icon | Negative |
|-----|------|------|----------|
| cash | Cash | banknote | false |
| equity | Equity | trending-up | false |
| property | Property | home | false |
| pension | Pension | piggy-bank | false |
| commodity | Commodity | gem | false |
| insurance | Insurance | shield | false |
| liability | Liability | credit-card | true |

### 2. Account Types (Categories)

Each type links to one asset type label:

| Key | Name | Asset Type |
|-----|------|------------|
| current | Current Account | cash |
| savings | Savings Account | cash |
| investment | Investment Account | equity |
| pension | Pension Account | pension |
| mortgage | Mortgage | liability |
| credit_card | Credit Card | liability |
| property | Property | property |
| insurance | Insurance Policy | insurance |
| commodity | Commodity Holding | commodity |

### 3. Commodities (Definitions)

Specific commodity items with prices:

| Key | Name | Unit | Price | Currency |
|-----|------|------|-------|----------|
| gold | Gold | oz | 2350 | USD |
| silver | Silver | oz | 28 | USD |
| platinum | Platinum | oz | 950 | USD |

### 4. Accounts (Concrete Instances)

Each account has:
- `account_type` → links to account type definition
- `asset_type` → inherited from account type (explicit for convenience)
- Optional: `commodity`, `quantity` for commodity accounts

## Config Files

```
config/
├── asset_types.yml      # 7 labels
├── account_types.yml    # 9 account type definitions
├── commodities.yml      # 3 commodity definitions
└── accounts.yml         # Concrete accounts
```

## Database Changes

### Models to Remove

- `Asset` (current child of Account)
- `AssetSnapshot`
- `PropertyValuation`
- `RentalTransaction`

### Account Model Updates

Add new fields:
- `asset_type` field (label)
- `account_type` field (category)
- `balance` field (current value)
- `commodity` field (optional, for commodity accounts)
- `quantity` field (optional, for commodity accounts)

Remove old fields:
- `domain`
- `role`
- `asset_type` (old meaning - repurposed)

## API Endpoints

| Method | Endpoint | Description |
|--------|----------|-------------|
| `GET` | `/api/asset-types` | Returns 7 asset type labels |
| `GET` | `/api/account-types` | Returns account type definitions |
| `GET` | `/api/commodity-types` | Returns commodity definitions |
| `GET` | `/api/accounts` | Returns accounts with type info |
| `GET` | `/api/accounts/{id}` | Returns account detail |
| `GET` | `/api/accounts/{id}/balance-history` | Returns balance time-series |
| `POST` | `/api/accounts` | Create account |
| `PUT` | `/api/accounts/{id}` | Update account |
| `PUT` | `/api/accounts/{id}/deactivate` | Deactivate account |
| `PUT` | `/api/accounts/{id}/activate` | Activate account |
| `DELETE` | `/api/accounts/{id}` | Delete account |

### Removed Endpoints

- `POST /api/assets` (old asset creation)
- `PUT /api/assets/{id}` (old asset update)
- `DELETE /api/assets/{id}` (old asset deletion)

## Frontend Changes

### Assets Page

- Show 7 asset type cards (no groups)
- Each card shows total balance of accounts with that label

### Accounts Page

- Account type tabs (current, savings, pension, etc.)
- Account cards with balance, type badge

### Account Detail Page

- Account info (name, type, institution, balance)
- Balance history (time-series chart)
- Related asset type info
- Edit/Deactivate buttons

## Implementation Order

1. Create 4 YAML config files
2. Update backend models (remove old models, update Account)
3. Update backend API endpoints
4. Update frontend hooks and pages
5. Test and verify
