# Accounts & Assets Page Split Design

## Overview

Split the current Assets page into two dedicated pages: **Accounts** (account management) and **Assets** (asset group statistics). Each page has its own URL and navigation tab.

## Motivation

The current Assets page conflates two concerns:
1. Account management (list, add, edit, deactivate accounts)
2. Asset overview (total values by group)

Separating these into dedicated pages improves clarity and follows the principle of single responsibility.

## Navigation

### Header Nav Order
```
Dashboard | Assets | Accounts | Rules | Reports | Settings
```

- `/assets` — Read-only asset group statistics (high-level overview)
- `/accounts` — Account management (detail operations)

### Dashboard Card Links
- "Accounts" card → `/accounts`
- "Assets" card → `/assets`

## Accounts Page (`/accounts`)

### Purpose
Manage accounts: view list, filter by type, add new accounts, navigate to account details.

### Layout
- **Header row:** "Accounts" title + "Show inactive" checkbox + "+ Add Account" button
- **Tab bar:** Filter by account type
- **Content:** Account card grid

### Account Type Tabs
| Tab Key | Label |
|---------|-------|
| `all` | All |
| `current` | Current |
| `savings` | Savings |
| `investment` | Investment |
| `property` | Property |
| `credit_card` | Credit Card |
| `pension` | Pension |
| `insurance` | Insurance |
| `brokerage` | Brokerage |

Each tab shows count in parentheses (e.g., "Savings (3)").

### Account Card
- Account name (bold)
- Type badge (e.g., "savings")
- Total balance (sum of `market_value` for all assets in account)
- Currency label
- "View" button → navigates to `/accounts/:id`

### Filtering Logic
1. If `activeType !== 'all'`, filter by `account.account_type === activeType`
2. If `showInactive === false`, filter by `account.is_active !== false`

### Empty State
When no accounts match filters, show: "No accounts found. Click '+ Add Account' to create one."

## Assets Page (`/assets`)

### Purpose
Read-only overview of asset distribution by group. No edit/add functionality.

### Layout
- **Header row:** "Assets" title (no buttons)
- **Content:** 5 group summary cards in 2-column grid

### Group Summary Card
Each card shows:
- Icon + Group name (e.g., 💰 Cash)
- Total value (sum of `market_value` for all assets in group, liabilities are negative)
- Account count (e.g., "3 accounts")
- Top 3 accounts by value (name + formatted value)

### Groups (from `config/asset_types.yaml`)
| Group Key | Icon | Label |
|-----------|------|-------|
| `cash` | banknote | Cash |
| `investment` | trending-up | Investments |
| `property` | home | Property |
| `insurance` | shield | Insurance |
| `liability` | credit-card | Liabilities |

### Calculation Logic
For each group:
1. Find all asset types where `type.group === groupKey`
2. Sum `asset.market_value` for matching assets
3. Apply negative sign if `type.negative === true` (liabilities)
4. Track which accounts contribute to this group
5. Sort accounts by value descending, take top 3

### Display Currency

The Assets (`/assets`) and Liabilities (`/liabilities`) overview pages each have a **display-currency selector** at the top of the page:

- Default value = `settings.base_currency` (fetched via `useSettings()`).
- Options pulled from `GET /api/fx-rates` (the currencies the system has rates for).
- Stored in local UI state (e.g. a Zustand store or `useState` lifted to the page) so the Dashboard can read the same selection.

Each group card renders **two** value columns:

| Field | Meaning |
|-------|---------|
| `value` | Native — sum of position values in their own currencies. Kept for reference, shown as a secondary muted line. |
| `currency_value` | Group total converted to the selected display currency using `/api/fx-rates` rates. Shown as the headline number. |

**Switching behavior:** selecting a new display currency triggers a **frontend-only recalculation** of every group's `currency_value` and the displayed currency label — no new backend call. The conversion uses the cached FX rates from `useQuery(['fx-rates'])`; the per-position native `value` is never modified, only the converted `currency_value` is recomputed.

Account (`/accounts/:id`) and Position (`/positions/:id`) detail pages keep their own currencies and are **not** affected by the display-currency selector.

### Empty State
When a group has no assets, show: "No assets in this group"

## Component Structure

```
web/src/
├── pages/
│   ├── Accounts.tsx          (NEW)
│   └── Assets.tsx            (REWRITE)
├── components/
│   ├── accounts/             (NEW DIRECTORY)
│   │   ├── AccountTypeTabs.tsx
│   │   └── AccountCardGrid.tsx
│   └── assets/
│       ├── AssetGroupCard.tsx  (NEW)
│       ├── AccountCard.tsx     (DELETE)
│       └── AccountList.tsx     (DELETE)
```

## File Changes

| Action | File | Description |
|--------|------|-------------|
| Create | `web/src/pages/Accounts.tsx` | Accounts page with type tabs |
| Create | `web/src/components/accounts/AccountTypeTabs.tsx` | Tab bar component |
| Create | `web/src/components/accounts/AccountCardGrid.tsx` | Card grid component |
| Create | `web/src/components/assets/AssetGroupCard.tsx` | Group summary card |
| Rewrite | `web/src/pages/Assets.tsx` | Group statistics view |
| Modify | `web/src/App.tsx` | Add `/accounts` route |
| Modify | `web/src/components/layout/Header.tsx` | Add "Accounts" nav item |
| Modify | `web/src/pages/Dashboard.tsx` | Update card links |
| Delete | `web/src/components/assets/AccountCard.tsx` | Replaced by AccountCardGrid |
| Delete | `web/src/components/assets/AccountList.tsx` | Replaced by AccountCardGrid |

## Data Flow

### Accounts Page
```
useAssets() → accounts → filter by type → AccountCardGrid
```

### Assets Page
```
useAssets() → accounts → group by asset type → calculate totals → AssetGroupCard[]
useAssetTypes() → groups config → determine which types belong to each group
```

## Testing

1. **Build verification:** `docker compose up -d --build`
2. **Navigation:** Header shows all 6 nav items with correct active state
3. **Accounts page:** Type tabs filter correctly, "Show inactive" works, cards show correct balances
4. **Assets page:** Group cards show correct totals, liabilities are negative, top 3 accounts shown
5. **Dashboard:** Cards link to correct pages
6. **Account detail:** Clicking account card navigates to `/accounts/:id`
