# Data Model Refactoring Implementation Plan

> **For agentic workers:** REQUIRED SUB-SKILL: Use superpowers:subagent-driven-development (recommended) or superpowers:executing-plans to implement this plan task-by-task. Steps use checkbox (`- [ ]`) syntax for tracking.

**Goal:** Refactor data model from Account → Asset to Asset (labels) → Account Types → Accounts using YAML config files.

**Architecture:** Replace current Asset model with YAML-based configuration. Asset types become labels (7 types), account types are defined in YAML, and accounts reference both. Remove old Asset, AssetSnapshot, PropertyValuation, and RentalTransaction models.

**Tech Stack:** Python/FastAPI backend, SQLAlchemy/SQLite database, React/TypeScript frontend, YAML config files.

## Global Constraints

- Python 3.11+
- FastAPI latest
- SQLAlchemy 2.0+ (use `Mapped` annotations)
- SQLite for database
- React 19 + TypeScript
- Vite for build
- TanStack Query for data fetching
- YAML config files in `config/` directory

---

## Task 1: Create YAML Config Files

**Files:**
- Create: `config/asset_types.yml`
- Create: `config/account_types.yml`
- Create: `config/commodities.yml`
- Create: `config/accounts.yml`

**Interfaces:**
- Consumes: None
- Produces: 4 YAML config files used by backend and frontend

- [ ] **Step 1: Create asset_types.yml**

```yaml
# config/asset_types.yml
# 7 asset type labels (no groups)

asset_types:
  cash:
    name: Cash
    icon: banknote
    description: Cash deposits and savings
    negative: false

  equity:
    name: Equity
    icon: trending-up
    description: Stocks and shares
    negative: false

  property:
    name: Property
    icon: home
    description: Real estate holdings
    negative: false

  pension:
    name: Pension
    icon: piggy-bank
    description: Pension funds
    negative: false

  commodity:
    name: Commodity
    icon: gem
    description: Gold, silver, and other commodities
    negative: false

  insurance:
    name: Insurance
    icon: shield
    description: Insurance policies
    negative: false

  liability:
    name: Liability
    icon: credit-card
    description: Loans and debts
    negative: true
```

- [ ] **Step 2: Create account_types.yml**

```yaml
# config/account_types.yml
# 9 account type definitions, each links to one asset type

account_types:
  current:
    name: Current Account
    asset_type: cash
    description: Daily banking current accounts

  savings:
    name: Savings Account
    asset_type: cash
    description: Savings accounts

  investment:
    name: Investment Account
    asset_type: equity
    description: Brokerage and investment accounts

  pension:
    name: Pension Account
    asset_type: pension
    description: Pension and retirement accounts

  mortgage:
    name: Mortgage
    asset_type: liability
    description: Property mortgage loans

  credit_card:
    name: Credit Card
    asset_type: liability
    description: Credit card balances

  property:
    name: Property
    asset_type: property
    description: Real estate property

  insurance:
    name: Insurance Policy
    asset_type: insurance
    description: Insurance policies

  commodity:
    name: Commodity Holding
    asset_type: commodity
    description: Physical commodity holdings
```

- [ ] **Step 3: Create commodities.yml**

```yaml
# config/commodities.yml
# 3 commodity definitions with current prices

commodities:
  gold:
    name: Gold
    unit: oz
    current_price: 2350
    currency: USD
    description: Gold bullion

  silver:
    name: Silver
    unit: oz
    current_price: 28
    currency: USD
    description: Silver bullion

  platinum:
    name: Platinum
    unit: oz
    current_price: 950
    currency: USD
    description: Platinum bullion
```

- [ ] **Step 4: Create accounts.yml**

```yaml
# config/accounts.yml
# Concrete account definitions

accounts:
  acc_barclay_current:
    name: Barclay Current Account
    account_type: current
    asset_type: cash
    institution: Barclay
    currency: GBP
    balance: 0
    is_active: true

  acc_barclay_savings:
    name: Barclay Savings
    account_type: savings
    asset_type: cash
    institution: Barclay
    currency: GBP
    balance: 5000
    is_active: true

  acc_aviva_pension:
    name: Aviva Pension
    account_type: pension
    asset_type: pension
    institution: Aviva
    currency: GBP
    balance: 25000
    is_active: true

  acc_mortgage:
    name: Barclay Mortgage
    account_type: mortgage
    asset_type: liability
    institution: Barclay
    currency: GBP
    balance: -150000
    is_active: true
```

- [ ] **Step 5: Verify config files exist**

Run: `ls -la config/*.yml`
Expected: See 4 new files

- [ ] **Step 6: Commit**

```bash
git add config/asset_types.yml config/account_types.yml config/commodities.yml config/accounts.yml
git commit -m "feat: add YAML config files for data model refactoring"
```

---

## Task 2: Update Backend Schemas

**Files:**
- Modify: `src/core/schemas.py`

**Interfaces:**
- Consumes: YAML config files from Task 1
- Produces: Pydantic models for config validation

- [ ] **Step 1: Read current schemas.py**

Read: `src/core/schemas.py`
Note: Current schemas include AccountConfig, AssetTypeConfig, AssetGroupConfig

- [ ] **Step 2: Add new schemas for asset_types.yml**

Add to `src/core/schemas.py`:

```python
class AssetTypeConfig(BaseModel):
    name: str
    icon: str
    description: str
    negative: bool = False

class AssetTypesConfig(BaseModel):
    asset_types: dict[str, AssetTypeConfig]
```

- [ ] **Step 3: Add new schemas for account_types.yml**

Add to `src/core/schemas.py`:

```python
class AccountTypeConfig(BaseModel):
    name: str
    asset_type: str
    description: str

class AccountTypesConfig(BaseModel):
    account_types: dict[str, AccountTypeConfig]
```

- [ ] **Step 4: Add new schemas for commodities.yml**

Add to `src/core/schemas.py`:

```python
class CommodityConfig(BaseModel):
    name: str
    unit: str
    current_price: float
    currency: str
    description: str

class CommoditiesConfig(BaseModel):
    commodities: dict[str, CommodityConfig]
```

- [ ] **Step 5: Add new schemas for accounts.yml**

Add to `src/core/schemas.py`:

```python
class AccountConfig(BaseModel):
    name: str
    account_type: str
    asset_type: str
    institution: str
    currency: str
    balance: float
    is_active: bool = True

class AccountsConfig(BaseModel):
    accounts: dict[str, AccountConfig]
```

- [ ] **Step 6: Remove old AssetTypeConfig and AssetGroupConfig**

Remove from `src/core/schemas.py`:

```python
# Remove these classes
class AssetTypeConfig(BaseModel):
    name: str
    group: str
    description: str
    negative: bool = False

class AssetGroupConfig(BaseModel):
    name: str
    icon: str
    order: int

class AssetTypesConfig(BaseModel):
    asset_types: dict[str, AssetTypeConfig]
    groups: dict[str, AssetGroupConfig]
```

- [ ] **Step 7: Test schema validation**

Run: `cd miniFi && python -c "from src.core.schemas import *; print('Schemas loaded successfully')"`
Expected: No errors

- [ ] **Step 8: Commit**

```bash
git add src/core/schemas.py
git commit -m "refactor: update Pydantic schemas for new data model"
```

---

## Task 3: Update Backend Config Loading

**Files:**
- Modify: `src/core/config.py`

**Interfaces:**
- Consumes: Pydantic schemas from Task 2
- Produces: Config loading functions for new YAML files

- [ ] **Step 1: Read current config.py**

Read: `src/core/config.py`
Note: Current functions load asset_types.yaml

- [ ] **Step 2: Update load_asset_types_config function**

Modify `src/core/config.py`:

```python
def load_asset_types_config() -> AssetTypesConfig:
    config_path = _get_config_path("asset_types.yml")
    data = _load_yaml(config_path)
    return AssetTypesConfig.model_validate(data)
```

- [ ] **Step 3: Add load_account_types_config function**

Add to `src/core/config.py`:

```python
def load_account_types_config() -> AccountTypesConfig:
    config_path = _get_config_path("account_types.yml")
    data = _load_yaml(config_path)
    return AccountTypesConfig.model_validate(data)
```

- [ ] **Step 4: Add load_commodities_config function**

Add to `src/core/config.py`:

```python
def load_commodities_config() -> CommoditiesConfig:
    config_path = _get_config_path("commodities.yml")
    data = _load_yaml(config_path)
    return CommoditiesConfig.model_validate(data)
```

- [ ] **Step 5: Add load_accounts_config function**

Add to `src/core/config.py`:

```python
def load_accounts_config() -> AccountsConfig:
    config_path = _get_config_path("accounts.yml")
    data = _load_yaml(config_path)
    return AccountsConfig.model_validate(data)
```

- [ ] **Step 6: Test config loading**

Run: `cd miniFi && python -c "from src.core.config import *; print(load_asset_types_config()); print(load_account_types_config()); print(load_commodities_config()); print(load_accounts_config())"`
Expected: Prints all 4 config objects

- [ ] **Step 7: Commit**

```bash
git add src/core/config.py
git commit -m "feat: add config loading functions for new YAML files"
```

---

## Task 4: Update Backend Database Models

**Files:**
- Modify: `src/core/models.py`

**Interfaces:**
- Consumes: None
- Produces: Updated Account model, removed Asset/AssetSnapshot/PropertyValuation/RentalTransaction models

- [ ] **Step 1: Read current models.py**

Read: `src/core/models.py`
Note: Current Account has domain, role, asset_type fields

- [ ] **Step 2: Update Account model**

Modify `src/core/models.py`:

```python
class Account(Base):
    __tablename__ = "accounts"

    id = Column(String, primary_key=True)
    name = Column(String, nullable=False)
    institution = Column(String, default="")
    country = Column(String, default="")
    account_type = Column(String, nullable=False)  # current, savings, pension, etc.
    asset_type = Column(String, nullable=False)  # cash, equity, property, etc.
    currency = Column(String, default="GBP")
    balance = Column(Float, default=0)  # Current balance
    commodity = Column(String, nullable=True)  # For commodity accounts (gold, silver, etc.)
    quantity = Column(Float, nullable=True)  # For commodity accounts (amount held)
    detail = Column(Text, default="")
    owner = Column(String, default="wei")
    is_active = Column(Boolean, default=True)
    created_at = Column(String, default=lambda: datetime.now().isoformat())
    updated_at = Column(String, nullable=True)

    # Relationships
    balance_history = relationship("AccountBalanceHistory", back_populates="account")
```

- [ ] **Step 3: Add AccountBalanceHistory model**

Add to `src/core/models.py`:

```python
class AccountBalanceHistory(Base):
    __tablename__ = "account_balance_history"

    id = Column(String, primary_key=True)
    account_id = Column(String, ForeignKey("accounts.id"), nullable=False)
    balance = Column(Float, nullable=False)
    date = Column(String, nullable=False)  # ISO date
    created_at = Column(String, default=lambda: datetime.now().isoformat())

    # Relationships
    account = relationship("Account", back_populates="balance_history")
```

- [ ] **Step 4: Remove old models**

Remove from `src/core/models.py`:

```python
# Remove these models
class Asset(Base):
    __tablename__ = "assets"
    # ... entire class

class AssetSnapshot(Base):
    __tablename__ = "asset_snapshots"
    # ... entire class

class PropertyValuation(Base):
    __tablename__ = "property_valuations"
    # ... entire class

class RentalTransaction(Base):
    __tablename__ = "rental_transactions"
    # ... entire class
```

- [ ] **Step 5: Update imports**

Update `src/core/models.py` imports to remove deleted models.

- [ ] **Step 6: Test model imports**

Run: `cd miniFi && python -c "from src.core.models import Account, AccountBalanceHistory; print('Models loaded successfully')"`
Expected: No errors

- [ ] **Step 7: Commit**

```bash
git add src/core/models.py
git commit -m "refactor: update Account model, remove old Asset models"
```

---

## Task 5: Update Backend API Routes

**Files:**
- Modify: `src/api/routes/accounts.py`
- Modify: `src/api/routes/assets.py`
- Modify: `src/api/routes/asset_types.py`

**Interfaces:**
- Consumes: Config loading functions from Task 3, Database models from Task 4
- Produces: Updated API endpoints

- [ ] **Step 1: Update asset_types.py**

Replace `src/api/routes/assets.py`:

```python
from fastapi import APIRouter
from src.core.config import load_asset_types_config

router = APIRouter()

@router.get("/api/asset-types")
def get_asset_types():
    config = load_asset_types_config()
    return config.model_dump()
```

- [ ] **Step 2: Create account_types.py**

Create `src/api/routes/account_types.py`:

```python
from fastapi import APIRouter
from src.core.config import load_account_types_config

router = APIRouter()

@router.get("/api/account-types")
def get_account_types():
    config = load_account_types_config()
    return config.model_dump()
```

- [ ] **Step 3: Create commodity_types.py**

Create `src/api/routes/commodity_types.py`:

```python
from fastapi import APIRouter
from src.core.config import load_commodities_config

router = APIRouter()

@router.get("/api/commodity-types")
def get_commodity_types():
    config = load_commodities_config()
    return config.model_dump()
```

- [ ] **Step 4: Update accounts.py**

Update `src/api/routes/accounts.py`:

```python
from datetime import datetime
from fastapi import APIRouter, HTTPException
from src.core.db import get_session
from src.core.models import Account, AccountBalanceHistory
from src.core.config import load_accounts_config
import uuid

router = APIRouter()

@router.get("/api/accounts")
def get_accounts():
    with get_session() as session:
        accounts = session.query(Account).all()
        return {"accounts": [
            {
                "id": a.id,
                "name": a.name,
                "institution": a.institution,
                "account_type": a.account_type,
                "asset_type": a.asset_type,
                "currency": a.currency,
                "balance": a.balance,
                "is_active": a.is_active,
                "created_at": a.created_at,
            }
            for a in accounts
        ]}

@router.get("/api/accounts/{account_id}")
def get_account(account_id: str):
    with get_session() as session:
        account = session.query(Account).filter(Account.id == account_id).first()
        if not account:
            raise HTTPException(status_code=404, detail="Account not found")
        return {
            "id": account.id,
            "name": account.name,
            "institution": account.institution,
            "account_type": account.account_type,
            "asset_type": account.asset_type,
            "currency": account.currency,
            "balance": account.balance,
            "commodity": account.commodity,
            "quantity": account.quantity,
            "is_active": account.is_active,
            "created_at": account.created_at,
        }

@router.post("/api/accounts")
def create_account(data: dict):
    with get_session() as session:
        account_id = data.get("id") or f"acc_{uuid.uuid4().hex[:12]}"
        account = Account(
            id=account_id,
            name=data["name"],
            institution=data.get("institution", ""),
            account_type=data["account_type"],
            asset_type=data["asset_type"],
            currency=data.get("currency", "GBP"),
            balance=data.get("balance", 0),
            commodity=data.get("commodity"),
            quantity=data.get("quantity"),
            is_active=data.get("is_active", True),
        )
        session.add(account)
    return {"status": "created", "account_id": account_id}

@router.put("/api/accounts/{account_id}")
def update_account(account_id: str, data: dict):
    with get_session() as session:
        account = session.query(Account).filter(Account.id == account_id).first()
        if not account:
            raise HTTPException(status_code=404, detail="Account not found")
        for key, value in data.items():
            if hasattr(account, key):
                setattr(account, key, value)
        account.updated_at = datetime.now().isoformat()
    return {"status": "updated", "account_id": account_id}

@router.put("/api/accounts/{account_id}/deactivate")
def deactivate_account(account_id: str):
    with get_session() as session:
        account = session.query(Account).filter(Account.id == account_id).first()
        if not account:
            raise HTTPException(status_code=404, detail="Account not found")
        account.is_active = False
        account.updated_at = datetime.now().isoformat()
    return {"status": "deactivated", "account_id": account_id}

@router.put("/api/accounts/{account_id}/activate")
def activate_account(account_id: str):
    with get_session() as session:
        account = session.query(Account).filter(Account.id == account_id).first()
        if not account:
            raise HTTPException(status_code=404, detail="Account not found")
        account.is_active = True
        account.updated_at = datetime.now().isoformat()
    return {"status": "activated", "account_id": account_id}

@router.delete("/api/accounts/{account_id}")
def delete_account(account_id: str):
    with get_session() as session:
        account = session.query(Account).filter(Account.id == account_id).first()
        if not account:
            raise HTTPException(status_code=404, detail="Account not found")
        session.delete(account)
    return {"status": "deleted", "account_id": account_id}

@router.get("/api/accounts/{account_id}/balance-history")
def get_account_balance_history(account_id: str, days: int = 30):
    with get_session() as session:
        account = session.query(Account).filter(Account.id == account_id).first()
        if not account:
            raise HTTPException(status_code=404, detail="Account not found")
        
        history = session.query(AccountBalanceHistory)\
            .filter(AccountBalanceHistory.account_id == account_id)\
            .order_by(AccountBalanceHistory.date.desc())\
            .limit(days)\
            .all()
        
        return {"history": [
            {
                "balance": h.balance,
                "date": h.date,
            }
            for h in history
        ]}
```

- [ ] **Step 5: Remove old assets.py**

Delete `src/api/routes/assets.py`

- [ ] **Step 6: Update main.py to remove old routes**

Update `src/main.py` to remove old assets router and add new routers.

- [ ] **Step 7: Test API endpoints**

Run: `cd miniFi && python -m uvicorn src.main:app --reload`
Test: `curl http://localhost:8000/api/asset-types`
Expected: Returns asset types config

- [ ] **Step 8: Commit**

```bash
git add src/api/routes/
git commit -m "refactor: update API routes for new data model"
```

---

## Task 6: Update Frontend Types and Hooks

**Files:**
- Modify: `web/src/lib/assetTypes.ts`
- Modify: `web/src/hooks/useAssets.ts`
- Modify: `web/src/hooks/useAccount.ts`
- Modify: `web/src/hooks/useAssetTypes.ts`
- Modify: `web/src/lib/api.ts`

**Interfaces:**
- Consumes: API endpoints from Task 5
- Produces: Updated TypeScript types and hooks

- [ ] **Step 1: Update assetTypes.ts**

Replace `web/src/lib/assetTypes.ts`:

```typescript
export interface AssetType {
  name: string;
  icon: string;
  description: string;
  negative?: boolean;
}

export interface AssetTypesConfig {
  asset_types: Record<string, AssetType>;
}

export function getAssetTypesSorted(config: AssetTypesConfig): Array<{ key: string } & AssetType> {
  return Object.entries(config.asset_types).map(([key, value]) => ({ key, ...value }));
}
```

- [ ] **Step 2: Create accountTypes.ts**

Create `web/src/lib/accountTypes.ts`:

```typescript
export interface AccountType {
  name: string;
  asset_type: string;
  description: string;
}

export interface AccountTypesConfig {
  account_types: Record<string, AccountType>;
}

export function getAccountTypesSorted(config: AccountTypesConfig): Array<{ key: string } & AccountType> {
  return Object.entries(config.account_types).map(([key, value]) => ({ key, ...value }));
}
```

- [ ] **Step 3: Create commodityTypes.ts**

Create `web/src/lib/commodityTypes.ts`:

```typescript
export interface CommodityType {
  name: string;
  unit: string;
  current_price: number;
  currency: string;
  description: string;
}

export interface CommodityTypesConfig {
  commodities: Record<string, CommodityType>;
}
```

- [ ] **Step 4: Update useAssets.ts**

Replace `web/src/hooks/useAssets.ts`:

```typescript
import { useQuery } from '@tanstack/react-query';
import { api } from '../lib/api';

interface AccountData {
  id: string;
  name: string;
  institution: string;
  account_type: string;
  asset_type: string;
  currency: string;
  balance: number;
  is_active: boolean;
  created_at: string;
}

interface AccountsData {
  accounts: AccountData[];
}

export function useAssets() {
  return useQuery<AccountsData>({
    queryKey: ['accounts'],
    queryFn: () => api.accounts.list() as Promise<AccountsData>,
  });
}
```

- [ ] **Step 5: Update useAccount.ts**

Replace `web/src/hooks/useAccount.ts`:

```typescript
import { useQuery } from '@tanstack/react-query';
import { api } from '../lib/api';

interface AccountData {
  id: string;
  name: string;
  institution: string;
  account_type: string;
  asset_type: string;
  currency: string;
  balance: number;
  commodity?: string;
  quantity?: number;
  is_active: boolean;
  created_at: string;
}

interface BalanceHistoryEntry {
  balance: number;
  date: string;
}

interface BalanceHistoryData {
  history: BalanceHistoryEntry[];
}

export function useAccount(id: string) {
  return useQuery<AccountData>({
    queryKey: ['account', id],
    queryFn: () => api.accounts.get(id) as Promise<AccountData>,
  });
}

export function useAccountBalanceHistory(id: string, days: number = 30) {
  return useQuery<BalanceHistoryData>({
    queryKey: ['account-balance-history', id, days],
    queryFn: () => api.accounts.balanceHistory(id, days) as Promise<BalanceHistoryData>,
  });
}
```

- [ ] **Step 6: Update useAssetTypes.ts**

Replace `web/src/hooks/useAssetTypes.ts`:

```typescript
import { useQuery } from '@tanstack/react-query';
import { api } from '../lib/api';
import { AssetTypesConfig } from '../lib/assetTypes';

export function useAssetTypes() {
  return useQuery<AssetTypesConfig>({
    queryKey: ['assetTypes'],
    queryFn: () => api.assetTypes.get() as Promise<AssetTypesConfig>,
  });
}
```

- [ ] **Step 7: Create useAccountTypes.ts**

Create `web/src/hooks/useAccountTypes.ts`:

```typescript
import { useQuery } from '@tanstack/react-query';
import { api } from '../lib/api';
import { AccountTypesConfig } from '../lib/accountTypes';

export function useAccountTypes() {
  return useQuery<AccountTypesConfig>({
    queryKey: ['accountTypes'],
    queryFn: () => api.accountTypes.get() as Promise<AccountTypesConfig>,
  });
}
```

- [ ] **Step 8: Update api.ts**

Update `web/src/lib/api.ts`:

```typescript
const API_BASE = '/api';

export async function fetchApi<T>(endpoint: string, options?: RequestInit): Promise<T> {
  const response = await fetch(`${API_BASE}${endpoint}`, {
    ...options,
    headers: {
      'Content-Type': 'application/json',
      ...options?.headers,
    },
  });
  
  if (!response.ok) {
    throw new Error(`API error: ${response.statusText}`);
  }
  
  return response.json();
}

export const api = {
  dashboard: {
    get: () => fetchApi('/dashboard'),
  },
  health: {
    get: () => fetchApi('/health'),
  },
  accounts: {
    list: () => fetchApi('/accounts'),
    get: (id: string) => fetchApi(`/accounts/${id}`),
    create: (data: any) => fetchApi('/accounts', { method: 'POST', body: JSON.stringify(data) }),
    update: (id: string, data: any) => fetchApi(`/accounts/${id}`, { method: 'PUT', body: JSON.stringify(data) }),
    deactivate: (id: string) => fetchApi(`/accounts/${id}/deactivate`, { method: 'PUT' }),
    activate: (id: string) => fetchApi(`/accounts/${id}/activate`, { method: 'PUT' }),
    delete: (id: string) => fetchApi(`/accounts/${id}`, { method: 'DELETE' }),
    balanceHistory: (id: string, days?: number) => fetchApi(`/accounts/${id}/balance-history${days ? `?days=${days}` : ''}`),
  },
  assetTypes: {
    get: () => fetchApi('/asset-types'),
  },
  accountTypes: {
    get: () => fetchApi('/account-types'),
  },
  commodityTypes: {
    get: () => fetchApi('/commodity-types'),
  },
  reports: {
    list: () => fetchApi('/reports'),
  },
  settings: {
    get: () => fetchApi('/settings'),
    update: (data: any) => fetchApi('/settings', { method: 'PUT', body: JSON.stringify(data) }),
  },
};
```

- [ ] **Step 9: Remove old assets API methods**

Remove from `web/src/lib/api.ts`:

```typescript
assets: {
  list: () => fetchApi('/assets'),
  create: (data: any) => fetchApi('/assets', { method: 'POST', body: JSON.stringify(data) }),
  update: (id: string, data: any) => fetchApi(`/assets/${id}`, { method: 'PUT', body: JSON.stringify(data) }),
  delete: (id: string) => fetchApi(`/assets/${id}`, { method: 'DELETE' }),
},
```

- [ ] **Step 10: Test TypeScript compilation**

Run: `cd web && npx tsc --noEmit`
Expected: No errors

- [ ] **Step 11: Commit**

```bash
git add web/src/lib/ web/src/hooks/
git commit -m "refactor: update frontend types and hooks for new data model"
```

---

## Task 7: Update Frontend Pages

**Files:**
- Modify: `web/src/pages/Assets.tsx`
- Modify: `web/src/pages/Accounts.tsx`
- Modify: `web/src/pages/AccountDetail.tsx`
- Modify: `web/src/components/accounts/AccountCardGrid.tsx`
- Modify: `web/src/components/accounts/AccountTypeTabs.tsx`

**Interfaces:**
- Consumes: Hooks from Task 6
- Produces: Updated page components

- [ ] **Step 1: Update Assets.tsx**

Replace `web/src/pages/Assets.tsx`:

```tsx
import { useMemo } from 'react';
import { useAssets } from '../hooks/useAssets';
import { useAssetTypes } from '../hooks/useAssetTypes';
import { Card, CardContent, CardHeader, CardTitle } from '../components/ui/card';
import { Skeleton } from '../components/ui/skeleton';

export function Assets() {
  const { data: accountsData, isLoading: isLoadingAccounts } = useAssets();
  const { data: assetTypesConfig, isLoading: isLoadingTypes } = useAssetTypes();

  const assetTypeStats = useMemo(() => {
    if (!accountsData || !assetTypesConfig) return [];

    const accounts = accountsData.accounts || [];
    const assetTypes = assetTypesConfig.asset_types;

    return Object.entries(assetTypes).map(([key, assetType]) => {
      let total = 0;
      const accountCount = accounts.filter(a => a.asset_type === key && a.is_active).length;
      
      accounts.forEach(account => {
        if (account.asset_type === key && account.is_active) {
          const sign = assetType.negative ? -1 : 1;
          total += account.balance * sign;
        }
      });

      return {
        key,
        name: assetType.name,
        icon: assetType.icon,
        total,
        currency: 'GBP', // Default, could be made dynamic
        accountCount,
        negative: assetType.negative,
      };
    });
  }, [accountsData, assetTypesConfig]);

  if (isLoadingAccounts || isLoadingTypes) {
    return (
      <div className="space-y-6">
        <Skeleton className="h-10 w-48" />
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
      <h1 className="text-2xl font-bold">Assets</h1>
      
      <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-3 gap-4">
        {assetTypeStats.map((stat) => (
          <Card key={stat.key}>
            <CardHeader className="flex flex-row items-center justify-between space-y-0 pb-2">
              <CardTitle className="text-sm font-medium">{stat.name}</CardTitle>
              <span className="text-2xl">{stat.icon}</span>
            </CardHeader>
            <CardContent>
              <div className="text-2xl font-bold">
                {new Intl.NumberFormat('en-US', {
                  style: 'currency',
                  currency: stat.currency,
                }).format(stat.total)}
              </div>
              <p className="text-xs text-muted-foreground">
                {stat.accountCount} account{stat.accountCount !== 1 ? 's' : ''}
              </p>
            </CardContent>
          </Card>
        ))}
      </div>
    </div>
  );
}
```

- [ ] **Step 2: Update Accounts.tsx**

Replace `web/src/pages/Accounts.tsx`:

```tsx
import { useMemo, useState } from 'react';
import { useNavigate } from 'react-router-dom';
import { useAssets } from '../hooks/useAssets';
import { AccountTypeTabs } from '../components/accounts/AccountTypeTabs';
import { AccountCardGrid } from '../components/accounts/AccountCardGrid';
import { Button } from '../components/ui/button';
import { Skeleton } from '../components/ui/skeleton';

export function Accounts() {
  const { data: accountsData, isLoading } = useAssets();
  const [activeType, setActiveType] = useState('all');
  const [showInactive, setShowInactive] = useState(false);
  const navigate = useNavigate();

  const accounts = accountsData?.accounts || [];

  const filteredAccounts = useMemo(() => {
    return accounts.filter(account => {
      if (!showInactive && !account.is_active) return false;
      if (activeType !== 'all' && account.account_type !== activeType) return false;
      return true;
    });
  }, [accounts, activeType, showInactive]);

  const typeCounts = useMemo(() => {
    const counts: Record<string, number> = { all: 0 };
    accounts.forEach(account => {
      if (account.is_active) {
        counts.all = (counts.all || 0) + 1;
        counts[account.account_type] = (counts[account.account_type] || 0) + 1;
      }
    });
    return counts;
  }, [accounts]);

  if (isLoading) {
    return (
      <div className="space-y-6">
        <Skeleton className="h-10 w-48" />
        <Skeleton className="h-12" />
        <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-3 gap-4">
          <Skeleton className="h-32" />
          <Skeleton className="h-32" />
          <Skeleton className="h-32" />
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
        typeCounts={typeCounts}
      />
      
      <AccountCardGrid accounts={filteredAccounts} />
    </div>
  );
}
```

- [ ] **Step 3: Update AccountCardGrid.tsx**

Replace `web/src/components/accounts/AccountCardGrid.tsx`:

```tsx
import { useNavigate } from 'react-router-dom';
import { Card, CardContent, CardHeader, CardTitle } from '../components/ui/card';
import { Button } from '../components/ui/button';

interface Account {
  id: string;
  name: string;
  account_type: string;
  asset_type: string;
  currency: string;
  balance: number;
  is_active: boolean;
}

interface AccountCardGridProps {
  accounts: Account[];
}

export function AccountCardGrid({ accounts }: AccountCardGridProps) {
  const navigate = useNavigate();

  if (accounts.length === 0) {
    return (
      <div className="text-center py-8 text-muted-foreground">
        No accounts found
      </div>
    );
  }

  return (
    <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-3 gap-4">
      {accounts.map((account) => (
        <Card 
          key={account.id} 
          className="cursor-pointer hover:shadow-md transition-shadow"
          onClick={() => navigate(`/accounts/${account.id}`)}
        >
          <CardHeader className="flex flex-row items-center justify-between space-y-0 pb-2">
            <CardTitle className="text-sm font-medium">{account.name}</CardTitle>
            <span className="text-xs px-2 py-1 rounded bg-muted">{account.account_type}</span>
          </CardHeader>
          <CardContent>
            <div className="text-2xl font-bold">
              {new Intl.NumberFormat('en-US', {
                style: 'currency',
                currency: account.currency,
              }).format(account.balance)}
            </div>
            <p className="text-xs text-muted-foreground">{account.asset_type}</p>
          </CardContent>
        </Card>
      ))}
    </div>
  );
}
```

- [ ] **Step 4: Update AccountTypeTabs.tsx**

Replace `web/src/components/accounts/AccountTypeTabs.tsx`:

```tsx
interface AccountTypeTabsProps {
  activeType: string;
  onTypeChange: (type: string) => void;
  typeCounts: Record<string, number>;
}

const ACCOUNT_TYPES = [
  { key: 'all', label: 'All' },
  { key: 'current', label: 'Current' },
  { key: 'savings', label: 'Savings' },
  { key: 'investment', label: 'Investment' },
  { key: 'pension', label: 'Pension' },
  { key: 'mortgage', label: 'Mortgage' },
  { key: 'credit_card', label: 'Credit Card' },
  { key: 'property', label: 'Property' },
  { key: 'insurance', label: 'Insurance' },
  { key: 'commodity', label: 'Commodity' },
];

export function AccountTypeTabs({ activeType, onTypeChange, typeCounts }: AccountTypeTabsProps) {
  return (
    <div className="flex flex-wrap gap-2">
      {ACCOUNT_TYPES.map((type) => (
        <button
          key={type.key}
          onClick={() => onTypeChange(type.key)}
          className={`px-3 py-1.5 rounded-md text-sm font-medium transition-colors ${
            activeType === type.key
              ? 'bg-primary text-primary-foreground'
              : 'bg-muted text-muted-foreground hover:bg-muted/80'
          }`}
        >
          {type.label}
          {typeCounts[type.key] !== undefined && (
            <span className="ml-1.5">({typeCounts[type.key]})</span>
          )}
        </button>
      ))}
    </div>
  );
}
```

- [ ] **Step 5: Update AccountDetail.tsx**

Replace `web/src/pages/AccountDetail.tsx`:

```tsx
import { useState } from 'react';
import { useParams, useNavigate } from 'react-router-dom';
import { useQueryClient } from '@tanstack/react-query';
import { useAccount, useAccountBalanceHistory } from '../hooks/useAccount';
import { api } from '../lib/api';
import { Button } from '../components/ui/button';
import { Card, CardContent, CardHeader, CardTitle } from '../components/ui/card';
import { Skeleton } from '../components/ui/skeleton';
import { EditAccountDialog } from '../components/assets/EditAccountDialog';

interface AccountData {
  id: string;
  name: string;
  institution: string;
  account_type: string;
  asset_type: string;
  currency: string;
  balance: number;
  commodity?: string;
  quantity?: number;
  is_active: boolean;
  created_at: string;
}

export function AccountDetail() {
  const { id } = useParams<{ id: string }>();
  const navigate = useNavigate();
  const queryClient = useQueryClient();
  
  const { data: account, isLoading: accountLoading } = useAccount(id!);
  const { data: historyData, isLoading: historyLoading } = useAccountBalanceHistory(id!, 30);

  const [editAccountDialogOpen, setEditAccountDialogOpen] = useState(false);

  if (accountLoading || historyLoading) {
    return (
      <div className="space-y-6">
        <Skeleton className="h-32" />
        <Skeleton className="h-64" />
      </div>
    );
  }

  const history = historyData?.history || [];

  const handleEditAccount = async (accountId: string, data: Partial<AccountData>) => {
    await api.accounts.update(accountId, data);
    queryClient.invalidateQueries({ queryKey: ['account', id] });
    queryClient.invalidateQueries({ queryKey: ['accounts'] });
  };

  const handleDeactivate = async () => {
    if (account && confirm(`Deactivate "${account.name}"? It will be hidden from active accounts.`)) {
      await api.accounts.deactivate(account.id);
      queryClient.invalidateQueries({ queryKey: ['accounts'] });
      navigate('/accounts');
    }
  };

  return (
    <div className="space-y-6">
      <div className="flex items-center gap-4">
        <Button variant="ghost" onClick={() => navigate('/accounts')}>
          ← Back
        </Button>
        <h1 className="text-2xl font-bold">{account?.name}</h1>
        {account?.is_active === false && (
          <span className="text-sm text-muted-foreground bg-muted px-2 py-1 rounded">Inactive</span>
        )}
      </div>

      <Card>
        <CardHeader>
          <CardTitle>Account Info</CardTitle>
        </CardHeader>
        <CardContent>
          <div className="grid grid-cols-2 gap-4">
            <div>
              <p className="text-sm text-muted-foreground">Balance</p>
              <p className="text-2xl font-bold">
                {new Intl.NumberFormat('en-US', {
                  style: 'currency',
                  currency: account?.currency,
                }).format(account?.balance || 0)}
              </p>
            </div>
            <div>
              <p className="text-sm text-muted-foreground">Currency</p>
              <p>{account?.currency}</p>
            </div>
            <div>
              <p className="text-sm text-muted-foreground">Account Type</p>
              <p>{account?.account_type}</p>
            </div>
            <div>
              <p className="text-sm text-muted-foreground">Asset Type</p>
              <p>{account?.asset_type}</p>
            </div>
            {account?.institution && (
              <div>
                <p className="text-sm text-muted-foreground">Institution</p>
                <p>{account.institution}</p>
              </div>
            )}
          </div>
        </CardContent>
      </Card>

      <Card>
        <CardHeader>
          <CardTitle>Balance History (30 days)</CardTitle>
        </CardHeader>
        <CardContent>
          {history.length > 0 ? (
            <div className="space-y-2">
              {history.map((entry, index) => (
                <div key={index} className="flex justify-between items-center p-2 border rounded">
                  <span className="text-sm text-muted-foreground">{entry.date}</span>
                  <span className="font-medium">
                    {new Intl.NumberFormat('en-US', {
                      style: 'currency',
                      currency: account?.currency,
                    }).format(entry.balance)}
                  </span>
                </div>
              ))}
            </div>
          ) : (
            <p className="text-center text-muted-foreground py-4">No balance history yet</p>
          )}
        </CardContent>
      </Card>

      <div className="flex gap-2">
        <Button variant="outline" onClick={() => setEditAccountDialogOpen(true)}>
          Edit Account
        </Button>
        {account?.is_active !== false && (
          <Button variant="destructive" onClick={handleDeactivate}>
            Deactivate
          </Button>
        )}
      </div>

      <EditAccountDialog
        open={editAccountDialogOpen}
        onOpenChange={setEditAccountDialogOpen}
        account={account || null}
        onSave={handleEditAccount}
      />
    </div>
  );
}
```

- [ ] **Step 6: Remove old components**

Delete from `web/src/components/assets/`:
- `AddAssetDialog.tsx`
- `EditAssetDialog.tsx`
- `AccountDetail.tsx` (old component)

- [ ] **Step 7: Test TypeScript compilation**

Run: `cd web && npx tsc --noEmit`
Expected: No errors

- [ ] **Step 8: Test frontend build**

Run: `cd web && npm run build`
Expected: Build succeeds

- [ ] **Step 9: Commit**

```bash
git add web/src/pages/ web/src/components/accounts/
git commit -m "refactor: update frontend pages for new data model"
```

---

## Task 8: Test and Verify

**Files:**
- None (testing only)

**Interfaces:**
- Consumes: All previous tasks
- Produces: Verified working system

- [ ] **Step 1: Rebuild Docker containers**

Run: `cd miniFi && docker compose down && docker compose up -d --build`

- [ ] **Step 2: Test API endpoints**

Run:
```bash
curl http://localhost:8000/api/asset-types
curl http://localhost:8000/api/account-types
curl http://localhost:8000/api/commodity-types
curl http://localhost:8000/api/accounts
```

- [ ] **Step 3: Test frontend pages**

Open browser and test:
- http://localhost/assets - Should show 7 asset type cards
- http://localhost/accounts - Should show accounts with type tabs
- http://localhost/accounts/{id} - Should show account detail with balance history

- [ ] **Step 4: Test account CRUD**

Test via API:
```bash
# Create account
curl -X POST http://localhost:8000/api/accounts \
  -H "Content-Type: application/json" \
  -d '{"name": "Test Account", "account_type": "savings", "asset_type": "cash", "currency": "GBP", "balance": 1000}'

# Update account
curl -X PUT http://localhost:8000/api/accounts/{id} \
  -H "Content-Type: application/json" \
  -d '{"balance": 2000}'

# Deactivate account
curl -X PUT http://localhost:8000/api/accounts/{id}/deactivate
```

- [ ] **Step 5: Verify all pages work**

Test in browser:
- Dashboard loads correctly
- Assets page shows 7 asset type cards with totals
- Accounts page shows accounts with type filtering
- Account detail shows info and balance history
- Edit/Deactivate buttons work

- [ ] **Step 6: Final commit**

```bash
git add -A
git commit -m "feat: complete data model refactoring"
```
