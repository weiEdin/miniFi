# Asset Type Grouping Implementation Plan

> **For agentic workers:** REQUIRED SUB-SKILL: Use superpowers:subagent-driven-development (recommended) or superpowers:executing-plans to implement this plan task-by-task. Steps use checkbox (`- [ ]`) syntax for tracking.

**Goal:** Replace domain-based tab grouping with asset_type-based grouping in the Assets page.

**Architecture:** Add a config file defining asset types and their groups, create an API endpoint to serve it, update the frontend to use config-driven grouping instead of hardcoded domain tabs.

**Tech Stack:** Python/FastAPI (backend), React/TypeScript (frontend), YAML config

## Global Constraints

- Backend: Python 3.14, FastAPI, SQLAlchemy ORM, SQLite
- Frontend: React 19, TypeScript, Vite, Tailwind CSS v4
- Config: YAML files in `config/` directory
- No database schema changes required
- Preserve existing Asset ID format (`{account_id}_{asset_type}_{name}`)
- Preserve analyzer logic (liquidity.py uses asset_type="cash")

---

## File Structure

| File | Action | Purpose |
|---|---|---|
| `config/asset_types.yaml` | Create | Asset type taxonomy and group definitions |
| `src/core/schemas.py` | Modify | Add AssetType config schema |
| `src/core/config.py` | Modify | Add `load_asset_types_config()` function |
| `src/api/routes/asset_types.py` | Create | API endpoint for asset type config |
| `src/api/app.py` | Modify | Register new router |
| `web/src/lib/assetTypes.ts` | Create | Frontend asset type definitions and helpers |
| `web/src/hooks/useAssetTypes.ts` | Create | React Query hook for asset types |
| `web/src/pages/Assets.tsx` | Modify | Replace domain tabs with asset_type groups |
| `web/src/components/assets/AddAssetDialog.tsx` | Modify | Config-driven asset_type dropdown |
| `web/src/components/assets/EditAssetDialog.tsx` | Modify | Config-driven asset_type dropdown |
| `web/src/components/import/ManualEntry.tsx` | Modify | Config-driven asset_type dropdown |

---

### Task 1: Create Asset Types Config

**Files:**
- Create: `config/asset_types.yaml`

**Interfaces:**
- Produces: YAML config consumed by backend API and frontend

- [ ] **Step 1: Create the config file**

```yaml
# config/asset_types.yaml
# Asset type taxonomy for miniFi
# Each asset_type belongs to a group used for frontend tab grouping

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

- [ ] **Step 2: Commit**

```bash
git add config/asset_types.yaml
git commit -m "feat: add asset types config for grouping"
```

---

### Task 2: Add Backend Config Loader

**Files:**
- Modify: `src/core/schemas.py`
- Modify: `src/core/config.py`

**Interfaces:**
- Produces: `load_asset_types_config()` function returning typed config

- [ ] **Step 1: Add schema to schemas.py**

Append to `src/core/schemas.py`:

```python
class AssetTypeConfig(BaseModel):
    name: str
    group: str
    description: str
    negative: bool = False


class AssetGroupConfig(BaseModel):
    name: str
    icon: str
    order: int = 0


class AssetTypesConfig(BaseModel):
    asset_types: dict[str, AssetTypeConfig]
    groups: dict[str, AssetGroupConfig]
```

- [ ] **Step 2: Add loader to config.py**

Append to `src/core/config.py`:

```python
def load_asset_types_config() -> AssetTypesConfig:
    config_path = Path(__file__).parent.parent.parent / "config" / "asset_types.yaml"
    with open(config_path) as f:
        data = yaml.safe_load(f)
    return AssetTypesConfig(**data)
```

- [ ] **Step 3: Commit**

```bash
git add src/core/schemas.py src/core/config.py
git commit -m "feat: add asset types config loader"
```

---

### Task 3: Add API Endpoint

**Files:**
- Create: `src/api/routes/asset_types.py`
- Modify: `src/api/app.py`

**Interfaces:**
- Consumes: `load_asset_types_config()`
- Produces: `GET /api/asset-types` endpoint

- [ ] **Step 1: Create route file**

```python
from fastapi import APIRouter
from src.core.config import load_asset_types_config

router = APIRouter()


@router.get("/api/asset-types")
def get_asset_types():
    config = load_asset_types_config()
    return {
        "asset_types": {k: v.model_dump() for k, v in config.asset_types.items()},
        "groups": {k: v.model_dump() for k, v in config.groups.items()},
    }
```

- [ ] **Step 2: Register router in app.py**

Find the router registration section in `src/api/app.py` and add:

```python
from src.api.routes.asset_types import router as asset_types_router
app.include_router(asset_types_router)
```

- [ ] **Step 3: Test the endpoint**

```bash
curl -s http://localhost:8000/api/asset-types | python3 -m json.tool | head -20
```

Expected: JSON response with asset_types and groups

- [ ] **Step 4: Commit**

```bash
git add src/api/routes/asset_types.py src/api/app.py
git commit -m "feat: add GET /api/asset-types endpoint"
```

---

### Task 4: Rebuild Backend Docker

**Files:**
- None (rebuild existing)

**Interfaces:**
- Consumes: New API endpoint
- Produces: Updated backend container

- [ ] **Step 1: Rebuild and restart backend**

```bash
docker compose up -d --build backend
```

- [ ] **Step 2: Verify endpoint works**

```bash
curl -s http://localhost/api/asset-types | python3 -m json.tool | head -20
```

Expected: JSON response with asset_types and groups

- [ ] **Step 3: Commit (no code changes, just verification)**

No commit needed for this step.

---

### Task 5: Create Frontend Asset Types Module

**Files:**
- Create: `web/src/lib/assetTypes.ts`
- Create: `web/src/hooks/useAssetTypes.ts`

**Interfaces:**
- Consumes: `GET /api/asset-types`
- Produces: `useAssetTypes()` hook, `getAssetGroup()` helper

- [ ] **Step 1: Create assetTypes.ts**

```typescript
// web/src/lib/assetTypes.ts

export interface AssetTypeConfig {
  name: string;
  group: string;
  description: string;
  negative: boolean;
}

export interface AssetGroupConfig {
  name: string;
  icon: string;
  order: number;
}

export interface AssetTypesData {
  asset_types: Record<string, AssetTypeConfig>;
  groups: Record<string, AssetGroupConfig>;
}

export function getAssetGroup(assetType: string, assetTypes: Record<string, AssetTypeConfig>): string {
  return assetTypes[assetType]?.group || 'other';
}

export function isNegativeAsset(assetType: string, assetTypes: Record<string, AssetTypeConfig>): boolean {
  return assetTypes[assetType]?.negative || false;
}

export function getGroupsSorted(groups: Record<string, AssetGroupConfig>): Array<{ id: string } & AssetGroupConfig> {
  return Object.entries(groups)
    .map(([id, config]) => ({ id, ...config }))
    .sort((a, b) => a.order - b.order);
}
```

- [ ] **Step 2: Create useAssetTypes.ts**

```typescript
// web/src/hooks/useAssetTypes.ts

import { useQuery } from '@tanstack/react-query';
import { api } from '../lib/api';
import { AssetTypesData } from '../lib/assetTypes';

export function useAssetTypes() {
  return useQuery<AssetTypesData>({
    queryKey: ['asset-types'],
    queryFn: () => api.assetTypes.get(),
  });
}
```

- [ ] **Step 3: Add API method to api.ts**

Append to the `api` object in `web/src/lib/api.ts`:

```typescript
  assetTypes: {
    get: () => fetchApi('/asset-types'),
  },
```

- [ ] **Step 4: Commit**

```bash
git add web/src/lib/assetTypes.ts web/src/hooks/useAssetTypes.ts web/src/lib/api.ts
git commit -m "feat: add frontend asset types module and hook"
```

---

### Task 6: Update Assets Page

**Files:**
- Modify: `web/src/pages/Assets.tsx`

**Interfaces:**
- Consumes: `useAssetTypes()` hook, `getGroupsSorted()` helper
- Produces: Dynamic tab rendering based on asset_type groups

- [ ] **Step 1: Rewrite Assets.tsx**

Replace the entire file content:

```typescript
import { useState } from 'react';
import { useAssets } from '../hooks/useAssets';
import { useAssetTypes } from '../hooks/useAssetTypes';
import { getGroupsSorted, getAssetGroup } from '../lib/assetTypes';
import { AccountList } from '../components/assets/AccountList';
import { Tabs, TabsContent, TabsList, TabsTrigger } from '../components/ui/tabs';
import { Button } from '../components/ui/button';
import { useNavigate } from 'react-router-dom';

export function Assets() {
  const { data, isLoading } = useAssets();
  const { data: assetTypesData } = useAssetTypes();
  const [activeTab, setActiveTab] = useState('');
  const [showInactive, setShowInactive] = useState(false);
  const navigate = useNavigate();

  if (isLoading) {
    return <div>Loading...</div>;
  }

  const accounts = data?.accounts || [];
  const assetTypes = assetTypesData?.asset_types || {};
  const groups = assetTypesData?.groups || {};
  const sortedGroups = getGroupsSorted(groups);

  // Set default tab to first group
  if (!activeTab && sortedGroups.length > 0) {
    setActiveTab(sortedGroups[0].id);
  }

  // Filter accounts by active tab's asset types
  const activeGroupTypes = Object.entries(assetTypes)
    .filter(([_, config]) => config.group === activeTab)
    .map(([type]) => type);

  let filteredAccounts = accounts.filter(account =>
    account.assets?.some(asset => activeGroupTypes.includes(asset.asset_type))
  );

  if (!showInactive) {
    filteredAccounts = filteredAccounts.filter(a => a.is_active !== false);
  }

  // Calculate total for active group
  const groupTotal = filteredAccounts.reduce((sum, account) => {
    const accountTotal = account.assets
      ?.filter(asset => activeGroupTypes.includes(asset.asset_type))
      .reduce((aSum, asset) => aSum + (asset.market_value || 0), 0) || 0;
    return sum + accountTotal;
  }, 0);

  return (
    <div className="space-y-6">
      <div className="flex items-center justify-between">
        <h1 className="text-2xl font-bold">Assets</h1>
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
      
      <Tabs value={activeTab} onValueChange={setActiveTab}>
        <TabsList>
          {sortedGroups.map((group) => (
            <TabsTrigger key={group.id} value={group.id}>
              {group.name}
            </TabsTrigger>
          ))}
        </TabsList>
        
        <TabsContent value={activeTab} className="mt-6">
          {groupTotal !== 0 && (
            <div className="mb-4 text-lg font-semibold">
              Total: {new Intl.NumberFormat('en-US', {
                style: 'currency',
                currency: 'GBP',
                minimumFractionDigits: 0,
              }).format(groupTotal)}
            </div>
          )}
          <AccountList
            accounts={filteredAccounts}
            onViewDetails={(id) => navigate(`/accounts/${id}`)}
          />
        </TabsContent>
      </Tabs>
    </div>
  );
}
```

- [ ] **Step 2: Rebuild frontend**

```bash
cd web && npm run build
```

Expected: Build succeeds

- [ ] **Step 3: Rebuild Docker**

```bash
docker compose up -d --build frontend
```

- [ ] **Step 4: Verify in browser**

Navigate to http://localhost and check Assets page

Expected: Tabs show Cash, Investments, Property, Insurance, Liabilities

- [ ] **Step 5: Commit**

```bash
git add web/src/pages/Assets.tsx
git commit -m "feat: replace domain tabs with asset_type groups"
```

---

### Task 7: Update AddAssetDialog

**Files:**
- Modify: `web/src/components/assets/AddAssetDialog.tsx`

**Interfaces:**
- Consumes: `useAssetTypes()` hook
- Produces: Config-driven asset_type dropdown

- [ ] **Step 1: Update AddAssetDialog**

Replace the hardcoded select options with config-driven ones:

```typescript
import { useState, useEffect } from 'react';
import { useAssetTypes } from '../../hooks/useAssetTypes';
import { Button } from '../ui/button';
import { Input } from '../ui/input';
import { Select, SelectContent, SelectItem, SelectTrigger, SelectValue } from '../ui/select';
import { Dialog, DialogContent, DialogHeader, DialogTitle, DialogFooter } from '../ui/dialog';

interface AddAssetDialogProps {
  open: boolean;
  onOpenChange: (open: boolean) => void;
  accountId: string;
  accountCurrency: string;
  onAdd: (data: { asset_type: string; name: string; market_value: number; currency: string }) => void;
}

export function AddAssetDialog({ open, onOpenChange, accountId, accountCurrency, onAdd }: AddAssetDialogProps) {
  const { data: assetTypesData } = useAssetTypes();
  const [assetType, setAssetType] = useState('');
  const [name, setName] = useState('');
  const [marketValue, setMarketValue] = useState('');

  useEffect(() => {
    if (open) {
      setAssetType('');
      setName('');
      setMarketValue('');
    }
  }, [open]);

  const handleSubmit = () => {
    if (assetType && name && marketValue) {
      onAdd({
        asset_type: assetType,
        name,
        market_value: parseFloat(marketValue),
        currency: accountCurrency,
      });
      onOpenChange(false);
    }
  };

  const assetTypes = assetTypesData?.asset_types || {};

  return (
    <Dialog open={open} onOpenChange={onOpenChange}>
      <DialogContent>
        <DialogHeader>
          <DialogTitle>Add Asset</DialogTitle>
        </DialogHeader>
        <div className="space-y-4 py-4">
          <Select value={assetType} onValueChange={setAssetType}>
            <SelectTrigger>
              <SelectValue placeholder="Select Asset Type" />
            </SelectTrigger>
            <SelectContent>
              {Object.entries(assetTypes).map(([type, config]) => (
                <SelectItem key={type} value={type}>
                  {config.name}
                </SelectItem>
              ))}
            </SelectContent>
          </Select>

          <Input
            placeholder="Asset Name"
            value={name}
            onChange={(e) => setName(e.target.value)}
          />

          <Input
            type="number"
            placeholder="Market Value"
            value={marketValue}
            onChange={(e) => setMarketValue(e.target.value)}
          />
        </div>
        <DialogFooter>
          <Button variant="outline" onClick={() => onOpenChange(false)}>Cancel</Button>
          <Button onClick={handleSubmit}>Add</Button>
        </DialogFooter>
      </DialogContent>
    </Dialog>
  );
}
```

- [ ] **Step 2: Rebuild and verify**

```bash
cd web && npm run build && docker compose up -d --build frontend
```

- [ ] **Step 3: Commit**

```bash
git add web/src/components/assets/AddAssetDialog.tsx
git commit -m "feat: config-driven asset_type dropdown in AddAssetDialog"
```

---

### Task 8: Update EditAssetDialog

**Files:**
- Modify: `web/src/components/assets/EditAssetDialog.tsx`

**Interfaces:**
- Consumes: `useAssetTypes()` hook
- Produces: Config-driven asset_type dropdown

- [ ] **Step 1: Update EditAssetDialog**

Replace the hardcoded select options with config-driven ones (similar to Task 7):

```typescript
import { useState, useEffect } from 'react';
import { useAssetTypes } from '../../hooks/useAssetTypes';
import { Button } from '../ui/button';
import { Input } from '../ui/input';
import { Select, SelectContent, SelectItem, SelectTrigger, SelectValue } from '../ui/select';
import { Dialog, DialogContent, DialogHeader, DialogTitle, DialogFooter } from '../ui/dialog';

interface Asset {
  id: string;
  name: string;
  asset_type: string;
  market_value: number;
  currency: string;
}

interface EditAssetDialogProps {
  open: boolean;
  onOpenChange: (open: boolean) => void;
  asset: Asset | null;
  onUpdate: (assetId: string, data: { asset_type: string; name: string; market_value: number; currency: string }) => void;
}

export function EditAssetDialog({ open, onOpenChange, asset, onUpdate }: EditAssetDialogProps) {
  const { data: assetTypesData } = useAssetTypes();
  const [assetType, setAssetType] = useState('');
  const [name, setName] = useState('');
  const [marketValue, setMarketValue] = useState('');

  useEffect(() => {
    if (asset) {
      setAssetType(asset.asset_type);
      setName(asset.name);
      setMarketValue(String(asset.market_value));
    }
  }, [asset, open]);

  const handleSubmit = () => {
    if (asset && assetType && name && marketValue) {
      onUpdate(asset.id, {
        asset_type: assetType,
        name,
        market_value: parseFloat(marketValue),
        currency: asset.currency,
      });
      onOpenChange(false);
    }
  };

  const assetTypes = assetTypesData?.asset_types || {};

  return (
    <Dialog open={open} onOpenChange={onOpenChange}>
      <DialogContent>
        <DialogHeader>
          <DialogTitle>Edit Asset</DialogTitle>
        </DialogHeader>
        <div className="space-y-4 py-4">
          <Select value={assetType} onValueChange={setAssetType}>
            <SelectTrigger>
              <SelectValue placeholder="Select Asset Type" />
            </SelectTrigger>
            <SelectContent>
              {Object.entries(assetTypes).map(([type, config]) => (
                <SelectItem key={type} value={type}>
                  {config.name}
                </SelectItem>
              ))}
            </SelectContent>
          </Select>

          <Input
            placeholder="Asset Name"
            value={name}
            onChange={(e) => setName(e.target.value)}
          />

          <Input
            type="number"
            placeholder="Market Value"
            value={marketValue}
            onChange={(e) => setMarketValue(e.target.value)}
          />
        </div>
        <DialogFooter>
          <Button variant="outline" onClick={() => onOpenChange(false)}>Cancel</Button>
          <Button onClick={handleSubmit}>Save</Button>
        </DialogFooter>
      </DialogContent>
    </Dialog>
  );
}
```

- [ ] **Step 2: Rebuild and verify**

```bash
cd web && npm run build && docker compose up -d --build frontend
```

- [ ] **Step 3: Commit**

```bash
git add web/src/components/assets/EditAssetDialog.tsx
git commit -m "feat: config-driven asset_type dropdown in EditAssetDialog"
```

---

### Task 9: Update ManualEntry

**Files:**
- Modify: `web/src/components/import/ManualEntry.tsx`

**Interfaces:**
- Consumes: `useAssetTypes()` hook
- Produces: Config-driven asset_type dropdown

- [ ] **Step 1: Update ManualEntry**

Replace the hardcoded select options with config-driven ones:

```typescript
import { useState } from 'react';
import { useAssetTypes } from '../../hooks/useAssetTypes';
import { Button } from '../ui/button';
import { Input } from '../ui/input';
import { Select, SelectContent, SelectItem, SelectTrigger, SelectValue } from '../ui/select';

interface ManualEntryProps {
  onAdd: (data: { asset_type: string; name: string; market_value: number; currency: string }) => void;
  currency: string;
}

export function ManualEntry({ onAdd, currency }: ManualEntryProps) {
  const { data: assetTypesData } = useAssetTypes();
  const [assetType, setAssetType] = useState('');
  const [name, setName] = useState('');
  const [marketValue, setMarketValue] = useState('');

  const handleSubmit = () => {
    if (assetType && name && marketValue) {
      onAdd({
        asset_type: assetType,
        name,
        market_value: parseFloat(marketValue),
        currency,
      });
      setAssetType('');
      setName('');
      setMarketValue('');
    }
  };

  const assetTypes = assetTypesData?.asset_types || {};

  return (
    <div className="space-y-4">
      <Select value={assetType} onValueChange={setAssetType}>
        <SelectTrigger>
          <SelectValue placeholder="Select Asset Type" />
        </SelectTrigger>
        <SelectContent>
          {Object.entries(assetTypes).map(([type, config]) => (
            <SelectItem key={type} value={type}>
              {config.name}
            </SelectItem>
          ))}
        </SelectContent>
      </Select>

      <Input
        placeholder="Asset Name"
        value={name}
        onChange={(e) => setName(e.target.value)}
      />

      <Input
        type="number"
        placeholder="Market Value"
        value={marketValue}
        onChange={(e) => setMarketValue(e.target.value)}
      />

      <Button onClick={handleSubmit}>Add Asset</Button>
    </div>
  );
}
```

- [ ] **Step 2: Rebuild and verify**

```bash
cd web && npm run build && docker compose up -d --build frontend
```

- [ ] **Step 3: Commit**

```bash
git add web/src/components/import/ManualEntry.tsx
git commit -m "feat: config-driven asset_type dropdown in ManualEntry"
```

---

### Task 10: Final Verification

**Files:**
- None (verification only)

**Interfaces:**
- Consumes: All previous tasks
- Produces: Working application

- [ ] **Step 1: Full rebuild**

```bash
docker compose down && docker compose up -d --build
```

- [ ] **Step 2: Verify backend API**

```bash
curl -s http://localhost/api/asset-types | python3 -m json.tool
```

Expected: Full asset types config

- [ ] **Step 3: Verify frontend**

Navigate to http://localhost and check:
- Assets page shows tabs: Cash, Investments, Property, Insurance, Liabilities
- Each tab filters accounts by asset_type
- Add/Edit Asset dialogs show config-driven dropdowns

- [ ] **Step 4: Run frontend tests (if any)**

```bash
cd web && npm test
```

- [ ] **Step 5: Final commit**

```bash
git add -A
git commit -m "feat: complete asset_type grouping implementation"
```
