# Account & Position Refactoring Design

## Overview

Refactor the `Account` model to be a pure container (basket specification), and introduce a `Position` model to hold actual financial holdings (the contents). Each Account can have multiple Positions, and each Position has its own value history.

**Analogy:** Account is the "basket" (type, institution, currency). Position is the "apple" or "pear" inside (asset type, value, currency).

## Motivation

Currently `Account` is overloaded — it holds both container metadata (name, institution) AND financial data (balance, asset_type, liability_type, market_value, mortgage_amount, commodity, quantity). This makes it impossible for a single account to hold multiple different assets. Separating these concerns enables:
- Multiple positions per account (e.g., an investment account holding both equity and fixed income)
- Per-position value tracking and history
- Cleaner data model aligned with real-world financial accounts

## Data Model

### Account (simplified)

| Field | Type | Description |
|-------|------|-------------|
| id | String PK | `acc_{uuid}` |
| name | String NOT NULL | Account name |
| institution | String | Institution name |
| country | String | Country |
| account_type | String NOT NULL | References account_types.yml |
| currency | String NOT NULL | Default currency, default "GBP" |
| detail | Text | Free-text notes |
| owner | String | Account holder, default "wei" |
| is_active | Boolean | Soft-delete flag |
| created_at | String | ISO datetime |
| updated_at | String | ISO datetime, nullable |

**Removed fields:** `asset_type`, `balance`, `liability_type`, `market_value`, `mortgage_amount`, `commodity`, `quantity`

### Position (new)

| Field | Type | Description |
|-------|------|-------------|
| id | String PK | `pos_{uuid}` |
| account_id | String FK | → accounts.id, CASCADE delete |
| name | String NOT NULL | User-defined label (e.g., "Apple Stock", "Main Savings") |
| type | String NOT NULL | `asset` or `liability` |
| asset_type | String nullable | References asset_types.yml (when type=asset) |
| liability_type | String nullable | References liability_types.yml (when type=liability) |
| value | Float | Current market value |
| currency | String NOT NULL | Position currency (may differ from account currency) |
| created_at | String | ISO datetime |
| updated_at | String | ISO datetime, nullable |

### PositionHistory (new)

| Field | Type | Description |
|-------|------|-------------|
| id | String PK | `posh_{uuid}` |
| position_id | String FK | → positions.id, CASCADE delete |
| value | Float NOT NULL | Value at this point in time |
| date | String NOT NULL | ISO date (YYYY-MM-DD) |
| created_at | String | ISO datetime |

**Constraint:** `UniqueConstraint("position_id", "date")` — one history entry per day per position.

**Behavior:** When `position.value` is updated, a history entry is automatically created/updated for today's date. Manual history entries can also be added.

### Removed Model

- `AccountBalanceHistory` — replaced by `PositionHistory`

## API Design

### Account Routes (simplified)

| Method | Endpoint | Description |
|--------|----------|-------------|
| GET | `/api/accounts` | List all accounts |
| GET | `/api/accounts/{id}` | Get account with positions summary |
| POST | `/api/accounts` | Create account |
| PUT | `/api/accounts/{id}` | Update account |
| DELETE | `/api/accounts/{id}` | Delete account (cascades positions) |
| PUT | `/api/accounts/{id}/deactivate` | Soft-deactivate |
| PUT | `/api/accounts/{id}/activate` | Reactivate |
| GET | `/api/accounts/{id}/positions` | List positions for account |

**Removed:** `balance-history` endpoints (add, delete, import, get)

### Position Routes (new)

| Method | Endpoint | Description |
|--------|----------|-------------|
| GET | `/api/positions?account_id=` | List positions (optional filter) |
| GET | `/api/positions/{id}` | Get position with latest value |
| POST | `/api/positions` | Create position |
| PUT | `/api/positions/{id}` | Update position (name, value, types) |
| DELETE | `/api/positions/{id}` | Delete position (cascades history) |
| GET | `/api/positions/{id}/history?days=` | Get value history |
| POST | `/api/positions/{id}/history` | Add/update history entry |
| DELETE | `/api/positions/{id}/history/{date}` | Delete history entry |

### Display Currency Rules

Currency display rules across pages:

| Page | Currency used | Convertible via selector? |
|------|---------------|----------------------------|
| Dashboard | Display currency (default `base_currency`) | Yes — selector lives on Assets/Liabilities pages |
| Assets overview (`/assets`) | Display currency (default `base_currency`) | Yes — this page's selector |
| Liabilities overview (`/liabilities`) | Display currency (default `base_currency`) | Yes — this page's selector |
| Account detail (`/accounts/:id`) | `account.currency` | No |
| Position detail (`/positions/:id`) | `position.currency` | No |

- The Assets/Liabilities pages render two columns per group: native `value` (sum in original currencies, muted) and `currency_value` (converted to the selected display currency, headline).
- Switching the display currency recomputes `currency_value` and the currency label **on the frontend** using cached `/api/fx-rates` rates — no backend call; native `value` is never modified.
- Account and Position detail pages always display in their own currency and are not affected by the display-currency selector.

### Dashboard Route (reworked)

Calculates net worth from Position values instead of Account.balance:
- Sum all active positions' values
- Liability positions subtract from net worth
- Cash positions contribute to cash_balance total

## Frontend Design

### AccountDetail Page (reworked)

- Account info card (name, type, institution, currency, status)
- Position cards grid below
  - Each card: name, type badge (asset/liability), value, currency, asset/liability type
  - Click → navigate to `/positions/{id}`
- "Add Position" button
- Edit/Deactivate account buttons

### PositionDetail Page (new)

- Position info card (name, type, value, currency, asset/liability type, updated_at)
- History list with entries (date, value)
  - Add history button
  - Delete history entry button
- "Update Value" action (sets current value + auto-logs today's history)
- Delete position button

### AddAccount Wizard (modified)

- Step 1: Account type selection (existing)
- Step 2: Account details (existing, minus financial fields)
- Step 3 (optional): "Add your first position" — name, type, asset_type/liability_type, value, currency
  - User can skip this step

### Assets/Liabilities Overview Pages (reworked)

- Summary aggregated from Position values grouped by asset_type / liability_type
- Drill-down shows positions of that type

## Database Migration

Fresh start — no data migration from old balance_history. Migration steps:

1. Drop columns from `accounts`: `asset_type`, `balance`, `liability_type`, `market_value`, `mortgage_amount`, `commodity`, `quantity`
2. Create `positions` table
3. Create `position_history` table
4. Drop `account_balance_history` table

## Files to Modify

### Backend
- `src/core/models.py` — Slim Account, add Position + PositionHistory, remove AccountBalanceHistory
- `src/api/routes/accounts.py` — Simplified CRUD, add positions sub-route
- `src/api/routes/dashboard.py` — Rework to use Position values
- `src/api/app.py` — Register positions router
- New: `src/api/routes/positions.py` — Position CRUD + history
- New: `alembic/versions/` — Migration file

### Frontend
- `web/src/lib/api.ts` — Add position endpoints, remove balance-history
- `web/src/hooks/useAccounts.ts` — Update AccountData type
- New: `web/src/hooks/usePositions.ts` — Position queries
- `web/src/pages/AccountDetail.tsx` — Rework to show positions
- New: `web/src/pages/PositionDetail.tsx` — Position detail + history
- `web/src/pages/AddAccount.tsx` — Add optional position step
- `web/src/components/accounts/` — Update/remove balance-related components
- `web/src/pages/Assets.tsx` — Rework aggregation
- `web/src/pages/Liabilities.tsx` — Rework aggregation
- `web/src/pages/AssetAccounts.tsx` — Rework to show positions
- `web/src/pages/LiabilityAccounts.tsx` — Rework to show positions
