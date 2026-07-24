# Accounts & Assets Tab Implementation Plan

> **For agentic workers:** REQUIRED SUB-SKILL: Use superpowers:subagent-driven-development (recommended) or superpowers:executing-plans to implement this plan task-by-task. Steps use checkbox (`- [ ]`) syntax for tracking.

**Goal:** Split the current Assets page into two dedicated pages — Accounts (account management) and Assets (asset group statistics) — each with its own URL and navigation tab.

**Architecture:** Create a new Accounts page with account type tabs and account cards. Rewrite the Assets page to show asset group statistics (total value, account count per group). Update navigation and routing.

**Tech Stack:** React 19 / TypeScript / Vite / Tailwind CSS v4 / React Router / TanStack Query / shadcn/ui (hand-written)

## Global Constraints

- React 19, Vite, TypeScript, Tailwind CSS v4
- shadcn/ui components (hand-written, no CLI)
- TanStack Query for data fetching
- React Router for navigation
- Config-driven asset types from `/api/asset-types`
- No backend changes needed
- All changes must pass `docker compose up -d --build` verification

---

### Task 1: Create AccountTypeTabs Component

**Files:**
- Create: `web/src/components/accounts/AccountTypeTabs.tsx`

**Interfaces:**
- Consumes: None (self-contained)
- Produces: `<AccountTypeTabs activeType, onTypeChange, counts />`

- [ ] **Step 1: Create the component directory**

```bash
mkdir -p web/src/components/accounts
```

- [ ] **Step 2: Create AccountTypeTabs.tsx**

```tsx
// web/src/components/accounts/AccountTypeTabs.tsx
import { Tabs, TabsList, TabsTrigger } from '../ui/tabs';

const accountTypes = [
  { key: 'all', label: 'All' },
  { key: 'current', label: 'Current' },
  { key: 'savings', label: 'Savings' },
  { key: 'investment', label: 'Investment' },
  { key: 'property', label: 'Property' },
  { key: 'credit_card', label: 'Credit Card' },
  { key: 'pension', label: 'Pension' },
  { key: 'insurance', label: 'Insurance' },
  { key: 'brokerage', label: 'Brokerage' },
];

interface AccountTypeTabsProps {
  activeType: string;
  onTypeChange: (type: string) => void;
  counts: Record<string, number>;
}

export function AccountTypeTabs({ activeType, onTypeChange, counts }: AccountTypeTabsProps) {
  return (
    <Tabs value={activeType} onValueChange={onTypeChange}>
      <TabsList>
        {accountTypes.map((type) => (
          <TabsTrigger key={type.key} value={type.key}>
            {type.label}
            {counts[type.key] !== undefined && (
              <span className="ml-1.5 text-xs text-zinc-400">({counts[type.key]})</span>
            )}
          </TabsTrigger>
        ))}
      </TabsList>
    </Tabs>
  );
}
```

- [ ] **Step 3: Build to verify no TypeScript errors**

```bash
cd web && npm run build
```

Expected: Build succeeds.

- [ ] **Step 4: Commit**

```bash
git add web/src/components/accounts/
git commit -m "feat: add AccountTypeTabs component"
```

---

### Task 2: Create AccountCardGrid Component

**Files:**
- Create: `web/src/components/accounts/AccountCardGrid.tsx`

**Interfaces:**
- Consumes: None (self-contained)
- Produces: `<AccountCardGrid accounts />`

- [ ] **Step 1: Create AccountCardGrid.tsx**

```tsx
// web/src/components/accounts/AccountCardGrid.tsx
import { Card, CardContent, CardHeader, CardTitle } from '../ui/card';
import { Badge } from '../ui/badge';
import { Button } from '../ui/button';
import { useNavigate } from 'react-router-dom';

interface Account {
  id: string;
  name: string;
  account_type: string;
  currency: string;
  is_active: boolean;
  assets?: Array<{
    market_value: number;
    currency: string;
  }>;
}

interface AccountCardGridProps {
  accounts: Account[];
}

function formatBalance(value: number, currency: string): string {
  return new Intl.NumberFormat('en-GB', {
    style: 'currency',
    currency,
    minimumFractionDigits: 0,
    maximumFractionDigits: 0,
  }).format(value);
}

export function AccountCardGrid({ accounts }: AccountCardGridProps) {
  const navigate = useNavigate();

  if (accounts.length === 0) {
    return (
      <div className="text-center py-12 text-muted-foreground">
        No accounts found. Click '+ Add Account' to create one.
      </div>
    );
  }

  return (
    <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-3 gap-4">
      {accounts.map((account) => {
        const totalBalance = account.assets?.reduce((sum, a) => sum + (a.market_value || 0), 0) || 0;
        return (
          <Card 
            key={account.id}
            className="cursor-pointer hover:bg-zinc-50 dark:hover:bg-zinc-800 transition-colors"
            onClick={() => navigate(`/accounts/${account.id}`)}
          >
            <CardHeader className="pb-2">
              <div className="flex items-center justify-between">
                <CardTitle className="text-lg">{account.name}</CardTitle>
                <Badge variant={account.is_active ? 'default' : 'secondary'}>
                  {account.account_type}
                </Badge>
              </div>
            </CardHeader>
            <CardContent>
              <div className="flex items-center justify-between">
                <div>
                  <div className="text-2xl font-bold">
                    {formatBalance(totalBalance, account.currency)}
                  </div>
                  <div className="text-sm text-muted-foreground">{account.currency}</div>
                </div>
                <Button 
                  variant="outline" 
                  size="sm"
                  onClick={(e) => {
                    e.stopPropagation();
                    navigate(`/accounts/${account.id}`);
                  }}
                >
                  View
                </Button>
              </div>
            </CardContent>
          </Card>
        );
      })}
    </div>
  );
}
```

- [ ] **Step 2: Build to verify no TypeScript errors**

```bash
cd web && npm run build
```

Expected: Build succeeds.

- [ ] **Step 3: Commit**

```bash
git add web/src/components/accounts/AccountCardGrid.tsx
git commit -m "feat: add AccountCardGrid component"
```

---

### Task 3: Create Accounts Page

**Files:**
- Create: `web/src/pages/Accounts.tsx`

**Interfaces:**
- Consumes: `useAssets()` from `web/src/hooks/useAssets.ts`, `AccountTypeTabs`, `AccountCardGrid`
- Produces: `<Accounts />` page component

- [ ] **Step 1: Create Accounts.tsx**

```tsx
// web/src/pages/Accounts.tsx
import { useState, useMemo } from 'react';
import { useAssets } from '../hooks/useAssets';
import { AccountTypeTabs } from '../components/accounts/AccountTypeTabs';
import { AccountCardGrid } from '../components/accounts/AccountCardGrid';
import { Button } from '../components/ui/button';
import { useNavigate } from 'react-router-dom';
import { Skeleton } from '../components/ui/skeleton';

export function Accounts() {
  const { data, isLoading } = useAssets();
  const [activeType, setActiveType] = useState('all');
  const [showInactive, setShowInactive] = useState(false);
  const navigate = useNavigate();

  const accounts = data?.accounts || [];

  const filteredAccounts = useMemo(() => {
    let filtered = accounts;
    if (activeType !== 'all') {
      filtered = filtered.filter((a) => a.account_type === activeType);
    }
    if (!showInactive) {
      filtered = filtered.filter((a) => a.is_active !== false);
    }
    return filtered;
  }, [accounts, activeType, showInactive]);

  const typeCounts = useMemo(() => {
    const counts: Record<string, number> = { all: accounts.length };
    for (const account of accounts) {
      counts[account.account_type] = (counts[account.account_type] || 0) + 1;
    }
    return counts;
  }, [accounts]);

  if (isLoading) {
    return (
      <div className="space-y-6">
        <Skeleton className="h-10 w-48" />
        <Skeleton className="h-10" />
        <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-3 gap-4">
          <Skeleton className="h-40" />
          <Skeleton className="h-40" />
          <Skeleton className="h-40" />
        </div>
      </div>
    );
  }

  return (
    <div className="space-y-6">
      <div className="flex items-center justify-between">
        <h1 className="text-2xl font-bold">Accounts</h1>
        <div className="flex items-center gap-4">
          <label className="flex items-center gap-2 text-sm">
            <input
              type="checkbox"
              checked={showInactive}
              onChange={(e) => setShowInactive(e.target.checked)}
              className="rounded"
            />
            Show inactive
          </label>
          <Button onClick={() => navigate('/accounts/new')}>+ Add Account</Button>
        </div>
      </div>

      <AccountTypeTabs
        activeType={activeType}
        onTypeChange={setActiveType}
        counts={typeCounts}
      />

      <AccountCardGrid accounts={filteredAccounts} />
    </div>
  );
}
```

- [ ] **Step 2: Build to verify no TypeScript errors**

```bash
cd web && npm run build
```

Expected: Build succeeds.

- [ ] **Step 3: Commit**

```bash
git add web/src/pages/Accounts.tsx
git commit -m "feat: add Accounts page with type tabs"
```

---

### Task 4: Create AssetGroupCard Component

**Files:**
- Create: `web/src/components/assets/AssetGroupCard.tsx`

**Interfaces:**
- Consumes: None (self-contained)
- Produces: `<AssetGroupCard icon, name, total, currency, accountCount, topAccounts />`

- [ ] **Step 1: Create AssetGroupCard.tsx**

```tsx
// web/src/components/assets/AssetGroupCard.tsx
import { Card, CardContent, CardHeader, CardTitle } from '../ui/card';

interface AssetGroupCardProps {
  icon: string;
  name: string;
  total: number;
  currency: string;
  accountCount: number;
  topAccounts: Array<{ name: string; value: number }>;
}

function formatValue(value: number, currency: string): string {
  return new Intl.NumberFormat('en-GB', {
    style: 'currency',
    currency,
    minimumFractionDigits: 0,
    maximumFractionDigits: 0,
  }).format(value);
}

export function AssetGroupCard({ icon, name, total, currency, accountCount, topAccounts }: AssetGroupCardProps) {
  return (
    <Card>
      <CardHeader className="pb-2">
        <div className="flex items-center justify-between">
          <CardTitle className="text-lg">
            {icon} {name}
          </CardTitle>
          <div className="text-2xl font-bold">{formatValue(total, currency)}</div>
        </div>
      </CardHeader>
      <CardContent>
        <div className="text-sm text-muted-foreground mb-2">
          {accountCount} account{accountCount !== 1 ? 's' : ''}
        </div>
        {topAccounts.length > 0 && (
          <div className="space-y-1">
            {topAccounts.slice(0, 3).map((account, i) => (
              <div key={i} className="flex justify-between text-sm">
                <span>{account.name}</span>
                <span className="text-muted-foreground">{formatValue(account.value, currency)}</span>
              </div>
            ))}
          </div>
        )}
      </CardContent>
    </Card>
  );
}
```

- [ ] **Step 2: Build to verify no TypeScript errors**

```bash
cd web && npm run build
```

Expected: Build succeeds.

- [ ] **Step 3: Commit**

```bash
git add web/src/components/assets/AssetGroupCard.tsx
git commit -m "feat: add AssetGroupCard component"
```

---

### Task 5: Rewrite Assets Page

**Files:**
- Rewrite: `web/src/pages/Assets.tsx`
- Delete: `web/src/components/assets/AccountCard.tsx`
- Delete: `web/src/components/assets/AccountList.tsx`

**Interfaces:**
- Consumes: `useAssets()`, `useAssetTypes()`, `AssetGroupCard`
- Produces: `<Assets />` page component

- [ ] **Step 1: Rewrite Assets.tsx**

```tsx
// web/src/pages/Assets.tsx
import { useMemo } from 'react';
import { useAssets } from '../hooks/useAssets';
import { useAssetTypes } from '../hooks/useAssetTypes';
import { AssetGroupCard } from '../components/assets/AssetGroupCard';
import { Skeleton } from '../components/ui/skeleton';

export function Assets() {
  const { data: assetsData, isLoading: isLoadingAssets } = useAssets();
  const { data: typesConfig, isLoading: isLoadingTypes } = useAssetTypes();

  const groupStats = useMemo(() => {
    if (!assetsData || !typesConfig) return [];

    const accounts = assetsData.accounts || [];
    const groups = typesConfig.groups;
    const assetTypes = typesConfig.asset_types;

    return Object.entries(groups).map(([groupKey, group]) => {
      let total = 0;
      let currency = 'GBP';
      const accountValues: Record<string, { name: string; value: number }> = {};

      for (const account of accounts) {
        for (const asset of account.assets || []) {
          const assetType = assetTypes[asset.asset_type];
          if (assetType?.group === groupKey) {
            const sign = assetType.negative ? -1 : 1;
            total += (asset.market_value || 0) * sign;
            currency = asset.currency;
            
            if (!accountValues[account.id]) {
              accountValues[account.id] = { name: account.name, value: 0 };
            }
            accountValues[account.id].value += (asset.market_value || 0) * sign;
          }
        }
      }

      const topAccounts = Object.values(accountValues)
        .sort((a, b) => b.value - a.value)
        .slice(0, 3);

      return {
        key: groupKey,
        icon: group.icon,
        name: group.name,
        total,
        currency,
        accountCount: Object.keys(accountValues).length,
        topAccounts,
      };
    });
  }, [assetsData, typesConfig]);

  if (isLoadingAssets || isLoadingTypes) {
    return (
      <div className="space-y-6">
        <Skeleton className="h-10 w-48" />
        <div className="grid grid-cols-1 md:grid-cols-2 gap-4">
          <Skeleton className="h-40" />
          <Skeleton className="h-40" />
          <Skeleton className="h-40" />
          <Skeleton className="h-40" />
        </div>
      </div>
    );
  }

  return (
    <div className="space-y-6">
      <h1 className="text-2xl font-bold">Assets</h1>
      
      <div className="grid grid-cols-1 md:grid-cols-2 gap-4">
        {groupStats.map((group) => (
          <AssetGroupCard
            key={group.key}
            icon={group.icon}
            name={group.name}
            total={group.total}
            currency={group.currency}
            accountCount={group.accountCount}
            topAccounts={group.topAccounts}
          />
        ))}
      </div>
    </div>
  );
}
```

- [ ] **Step 2: Delete old AccountCard and AccountList**

```bash
rm web/src/components/assets/AccountCard.tsx
rm web/src/components/assets/AccountList.tsx
```

- [ ] **Step 3: Build to verify no TypeScript errors**

```bash
cd web && npm run build
```

Expected: Build succeeds.

- [ ] **Step 4: Commit**

```bash
git add -A
git commit -m "feat: rewrite Assets page with group statistics"
```

---

### Task 6: Update Routing and Navigation

**Files:**
- Modify: `web/src/App.tsx` (add route)
- Modify: `web/src/components/layout/Header.tsx` (add nav item)

**Interfaces:**
- Consumes: `Accounts` page from Task 3
- Produces: `/accounts` route, "Accounts" nav item

- [ ] **Step 1: Add Accounts route to App.tsx**

```tsx
// web/src/App.tsx — add import and route
import { Accounts } from './pages/Accounts';

// In Routes:
<Route path="/accounts" element={<Accounts />} />
```

- [ ] **Step 2: Add Accounts to Header navigation**

```tsx
// web/src/components/layout/Header.tsx — add to navItems
const navItems = [
  { path: '/', label: 'Dashboard' },
  { path: '/assets', label: 'Assets' },
  { path: '/accounts', label: 'Accounts' },  // NEW
  { path: '/rules', label: 'Rules' },
  { path: '/reports', label: 'Reports' },
  { path: '/settings', label: 'Settings' },
];
```

- [ ] **Step 3: Build and verify**

```bash
cd web && npm run build
```

Expected: Build succeeds.

- [ ] **Step 4: Commit**

```bash
git add web/src/App.tsx web/src/components/layout/Header.tsx
git commit -m "feat: add Accounts route and navigation"
```

---

### Task 7: Update Dashboard Card Links

**Files:**
- Modify: `web/src/pages/Dashboard.tsx` (update links)

**Interfaces:**
- Consumes: None
- Produces: Dashboard cards link to correct pages

- [ ] **Step 1: Update Dashboard.tsx links**

```tsx
// web/src/pages/Dashboard.tsx — change '/assets' to '/accounts' for Accounts card
// Line 57: onClick={() => navigate('/accounts')}
```

- [ ] **Step 2: Build and verify**

```bash
cd web && npm run build
```

Expected: Build succeeds.

- [ ] **Step 3: Commit**

```bash
git add web/src/pages/Dashboard.tsx
git commit -m "feat: update Dashboard card links"
```

---

### Task 8: Final Docker Verification

**Files:** None (verification only)

- [ ] **Step 1: Full Docker rebuild**

```bash
docker compose down
docker compose up -d --build
```

- [ ] **Step 2: Verify navigation**

Open http://localhost and verify:
- Header shows: Dashboard | Assets | Accounts | Rules | Reports | Settings
- Dashboard's "Accounts" card links to `/accounts`
- Dashboard's "Assets" card links to `/assets`

- [ ] **Step 3: Verify Accounts page**

Navigate to http://localhost/accounts:
- Account type tabs visible (All, Current, Savings, etc.)
- Account cards show name, type badge, balance
- Click card navigates to account detail
- "+ Add Account" button works
- "Show inactive" toggle works

- [ ] **Step 4: Verify Assets page**

Navigate to http://localhost/assets:
- Group cards visible (Cash, Investment, Property, Insurance, Liability)
- Each group shows icon, name, total value, account count, top accounts

- [ ] **Step 5: Final commit**

```bash
git add -A
git status
git commit -m "feat: complete Accounts and Assets tab split" || echo "Nothing to commit"
```
