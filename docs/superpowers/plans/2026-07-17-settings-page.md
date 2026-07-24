# Settings Page Implementation Plan

> **For agentic workers:** REQUIRED SUB-SKILL: Use superpowers:subagent-driven-development (recommended) or superpowers:executing-plans to implement this plan task-by-task. Steps use checkbox (`- [ ]`) syntax for tracking.

**Goal:** Fix the Settings page to display and edit system configuration from `config/settings.yaml` instead of rule thresholds.

**Architecture:** Backend reads/writes `config/settings.yaml` via new API endpoints. Frontend uses React Query hooks to fetch and update settings through a form with four sections (General, Exchange Rate, Health Score, Transfer Matching).

**Tech Stack:** Python 3.14 / FastAPI / PyYAML / React 19 / TypeScript / React Query / Tailwind CSS v4 / shadcn/ui

## Global Constraints

- Python 3.14, FastAPI, Pydantic v2
- React 19, Vite, TypeScript, Tailwind CSS v4
- Config files in `config/` directory (YAML)
- No database changes needed
- All changes must pass `docker compose up -d --build` verification

---

### Task 1: Create Backend Settings API Endpoint

**Files:**
- Create: `src/api/routes/settings.py`
- Modify: `src/api/app.py:1` (register router)

**Interfaces:**
- Consumes: `load_settings_config()` from `src/core/config.py`, `SettingsConfig` from `src/core/schemas.py`
- Produces: `GET /api/settings` returns settings JSON, `PUT /api/settings` updates YAML

- [ ] **Step 1: Create settings route file**

```python
# src/api/routes/settings.py
from pathlib import Path

import yaml
from fastapi import APIRouter

from src.core.config import load_settings_config
from src.core.schemas import SettingsConfig

router = APIRouter()

CONFIG_DIR = Path(__file__).parent.parent.parent / "config"


@router.get("/api/settings")
def get_settings():
    config = load_settings_config()
    return config.model_dump()


@router.put("/api/settings")
def update_settings(data: SettingsConfig):
    config_path = CONFIG_DIR / "settings.yaml"
    with open(config_path, "w") as f:
        yaml.dump(data.model_dump(), f, default_flow_style=False, allow_unicode=True)
    return data.model_dump()
```

- [ ] **Step 2: Register router in app.py**

```python
# src/api/app.py — add after existing router imports
from src.api.routes.settings import router as settings_router
app.include_router(settings_router)
```

- [ ] **Step 3: Rebuild backend and test**

```bash
docker compose up -d --build backend
sleep 5
curl -s http://localhost/api/settings | python3 -m json.tool
```

Expected: Returns settings JSON with `base_currency`, `fx_provider`, `health_score`, `transfer_matching`.

- [ ] **Step 4: Test PUT endpoint**

```bash
curl -s -X PUT http://localhost/api/settings \
  -H 'Content-Type: application/json' \
  -d '{"base_currency":"USD","fx_provider":"frankfurter","health_score":{"weights":{"liquidity":0.3,"cashflow":0.15,"debt":0.15,"concentration":0.15,"staleness":0.15,"action":0.1},"status_weights":{"green":85,"yellow":55,"red":20}},"transfer_matching":{"enabled":true,"rules":[]}}' | python3 -m json.tool

# Verify YAML was updated
cat config/settings.yaml | head -5

# Revert to original
curl -s -X PUT http://localhost/api/settings \
  -H 'Content-Type: application/json' \
  -d '{"base_currency":"CNY","fx_provider":"frankfurter","health_score":{"weights":{"liquidity":0.25,"cashflow":0.15,"debt":0.15,"concentration":0.15,"staleness":0.15,"action":0.15},"status_weights":{"green":85,"yellow":55,"red":20}},"transfer_matching":{"enabled":true,"rules":[]}}' > /dev/null
```

Expected: YAML file updates, then reverts.

- [ ] **Step 5: Commit**

```bash
git add src/api/routes/settings.py src/api/app.py
git commit -m "feat: add GET/PUT /api/settings endpoints"
```

---

### Task 2: Create Frontend Settings Hook and API Method

**Files:**
- Create: `web/src/hooks/useSettings.ts`
- Modify: `web/src/lib/api.ts:72-75`

**Interfaces:**
- Consumes: `api` from `web/src/lib/api.ts`
- Produces: `useSettings()` hook, `useUpdateSettings()` hook, `api.settings.get()`, `api.settings.update()`

- [ ] **Step 1: Add settings methods to api.ts**

```typescript
// web/src/lib/api.ts — add after assetTypes
settings: {
  get: () => fetchApi('/settings'),
  update: (data: any) => fetchApi('/settings', { method: 'PUT', body: JSON.stringify(data) }),
},
```

- [ ] **Step 2: Create useSettings hook**

```typescript
// web/src/hooks/useSettings.ts
import { useQuery, useMutation, useQueryClient } from '@tanstack/react-query';
import { api } from '../lib/api';

export interface Settings {
  base_currency: string;
  fx_provider: string;
  health_score: {
    weights: {
      liquidity: number;
      cashflow: number;
      debt: number;
      concentration: number;
      staleness: number;
      action: number;
    };
    status_weights: {
      green: number;
      yellow: number;
      red: number;
    };
  };
  transfer_matching: {
    enabled: boolean;
    rules: any[];
  };
}

export function useSettings() {
  return useQuery<Settings>({
    queryKey: ['settings'],
    queryFn: () => api.settings.get() as Promise<Settings>,
  });
}

export function useUpdateSettings() {
  const queryClient = useQueryClient();
  return useMutation({
    mutationFn: (data: Settings) => api.settings.update(data),
    onSuccess: () => {
      queryClient.invalidateQueries({ queryKey: ['settings'] });
    },
  });
}
```

- [ ] **Step 3: Build and verify no TypeScript errors**

```bash
cd web && npm run build
```

Expected: Build succeeds.

- [ ] **Step 4: Commit**

```bash
git add web/src/lib/api.ts web/src/hooks/useSettings.ts
git commit -m "feat: add frontend settings hook and API method"
```

---

### Task 3: Rewrite Settings Page and Form

**Files:**
- Modify: `web/src/pages/Settings.tsx`
- Modify: `web/src/components/settings/SettingsForm.tsx`

**Interfaces:**
- Consumes: `useSettings()`, `useUpdateSettings()` from `web/src/hooks/useSettings.ts`
- Produces: Settings page with four sections

- [ ] **Step 1: Rewrite SettingsForm component**

```tsx
// web/src/components/settings/SettingsForm.tsx
import { useState, useEffect } from 'react';
import { Button } from '../ui/button';
import { Input } from '../ui/input';
import { Card, CardContent, CardHeader, CardTitle } from '../ui/card';
import { Label } from '../ui/label';
import { Badge } from '../ui/badge';
import {
  Select,
  SelectContent,
  SelectItem,
  SelectTrigger,
  SelectValue,
} from '../ui/select';
import type { Settings } from '../../hooks/useSettings';

interface SettingsFormProps {
  settings: Settings;
  onSave: (data: Settings) => void;
  isSaving: boolean;
}

export function SettingsForm({ settings, onSave, isSaving }: SettingsFormProps) {
  const [formData, setFormData] = useState<Settings>(settings);

  useEffect(() => {
    setFormData(settings);
  }, [settings]);

  const updateWeight = (key: keyof Settings['health_score']['weights'], value: number) => {
    setFormData({
      ...formData,
      health_score: {
        ...formData.health_score,
        weights: {
          ...formData.health_score.weights,
          [key]: value,
        },
      },
    });
  };

  const updateStatusWeight = (key: keyof Settings['health_score']['status_weights'], value: number) => {
    setFormData({
      ...formData,
      health_score: {
        ...formData.health_score,
        status_weights: {
          ...formData.health_score.status_weights,
          [key]: value,
        },
      },
    });
  };

  return (
    <div className="space-y-6">
      <div className="flex items-center justify-between">
        <h2 className="text-lg font-semibold">System Configuration</h2>
        <Button onClick={() => onSave(formData)} disabled={isSaving}>
          {isSaving ? 'Saving...' : 'Save Changes'}
        </Button>
      </div>

      {/* General Section */}
      <Card>
        <CardHeader>
          <CardTitle>General</CardTitle>
        </CardHeader>
        <CardContent className="space-y-4">
          <div className="space-y-2">
            <Label>Base Currency</Label>
            <Select
              value={formData.base_currency}
              onValueChange={(value) => setFormData({ ...formData, base_currency: value })}
            >
              <SelectTrigger className="w-48">
                <SelectValue />
              </SelectTrigger>
              <SelectContent>
                <SelectItem value="CNY">CNY (Chinese Yuan)</SelectItem>
                <SelectItem value="USD">USD (US Dollar)</SelectItem>
                <SelectItem value="GBP">GBP (British Pound)</SelectItem>
                <SelectItem value="EUR">EUR (Euro)</SelectItem>
              </SelectContent>
            </Select>
          </div>
        </CardContent>
      </Card>

      {/* Exchange Rate Section */}
      <Card>
        <CardHeader>
          <CardTitle>Exchange Rate</CardTitle>
        </CardHeader>
        <CardContent className="space-y-4">
          <div className="space-y-2">
            <Label>Provider</Label>
            <Select
              value={formData.fx_provider}
              onValueChange={(value) => setFormData({ ...formData, fx_provider: value })}
            >
              <SelectTrigger className="w-48">
                <SelectValue />
              </SelectTrigger>
              <SelectContent>
                <SelectItem value="frankfurter">Frankfurter (ECB data)</SelectItem>
              </SelectContent>
            </Select>
            <p className="text-sm text-muted-foreground">
              Exchange rates provided by European Central Bank via Frankfurter API
            </p>
          </div>
        </CardContent>
      </Card>

      {/* Health Score Section */}
      <Card>
        <CardHeader>
          <CardTitle>Health Score Weights</CardTitle>
        </CardHeader>
        <CardContent className="space-y-6">
          <div className="grid grid-cols-2 gap-4">
            {Object.entries(formData.health_score.weights).map(([key, value]) => (
              <div key={key} className="space-y-2">
                <Label className="capitalize">{key}</Label>
                <div className="flex items-center gap-2">
                  <Input
                    type="number"
                    step="0.05"
                    min="0"
                    max="1"
                    className="w-24"
                    value={value}
                    onChange={(e) => updateWeight(key as keyof Settings['health_score']['weights'], parseFloat(e.target.value))}
                  />
                  <span className="text-sm text-muted-foreground">
                    {Math.round(value * 100)}%
                  </span>
                </div>
              </div>
            ))}
          </div>

          <div className="border-t pt-4">
            <h4 className="font-medium mb-4">Status Thresholds</h4>
            <div className="grid grid-cols-3 gap-4">
              {Object.entries(formData.health_score.status_weights).map(([key, value]) => (
                <div key={key} className="space-y-2">
                  <Label className="capitalize">{key}</Label>
                  <Input
                    type="number"
                    min="0"
                    max="100"
                    className="w-24"
                    value={value}
                    onChange={(e) => updateStatusWeight(key as keyof Settings['health_score']['status_weights'], parseFloat(e.target.value))}
                  />
                </div>
              ))}
            </div>
          </div>
        </CardContent>
      </Card>

      {/* Transfer Matching Section */}
      <Card>
        <CardHeader>
          <CardTitle>Transfer Matching</CardTitle>
        </CardHeader>
        <CardContent>
          <div className="flex items-center justify-between">
            <div>
              <Label>Enable Transfer Matching</Label>
              <p className="text-sm text-muted-foreground">
                Automatically match transfers between accounts
              </p>
            </div>
            <Button
              variant={formData.transfer_matching.enabled ? "default" : "outline"}
              size="sm"
              onClick={() =>
                setFormData({
                  ...formData,
                  transfer_matching: { ...formData.transfer_matching, enabled: !formData.transfer_matching.enabled },
                })
              }
            >
              {formData.transfer_matching.enabled ? 'Enabled' : 'Disabled'}
            </Button>
          </div>
        </CardContent>
      </Card>
    </div>
  );
}
```

- [ ] **Step 2: Rewrite Settings page**

```tsx
// web/src/pages/Settings.tsx
import { useSettings, useUpdateSettings } from '../hooks/useSettings';
import { SettingsForm } from '../components/settings/SettingsForm';
import { Skeleton } from '../components/ui/skeleton';

export function Settings() {
  const { data: settings, isLoading } = useSettings();
  const updateSettings = useUpdateSettings();

  if (isLoading) {
    return <Skeleton className="h-64" />;
  }

  if (!settings) {
    return <div>Failed to load settings</div>;
  }

  return (
    <div className="space-y-6">
      <h1 className="text-2xl font-bold">Settings</h1>
      <SettingsForm
        settings={settings}
        onSave={(data) => updateSettings.mutate(data)}
        isSaving={updateSettings.isPending}
      />
    </div>
  );
}
```

- [ ] **Step 3: Build frontend**

```bash
cd web && npm run build
```

Expected: Build succeeds.

- [ ] **Step 4: Rebuild Docker and verify**

```bash
docker compose up -d --build
sleep 5
curl -s http://localhost/api/settings | python3 -c "import sys,json; d=json.load(sys.stdin); print('base_currency:', d['base_currency'])"
```

Expected: `base_currency: CNY`

- [ ] **Step 5: Commit**

```bash
git add web/src/pages/Settings.tsx web/src/components/settings/SettingsForm.tsx
git commit -m "feat: rewrite Settings page with config-driven form"
```

---

### Task 4: Final Verification

**Files:** None (verification only)

- [ ] **Step 1: Full Docker rebuild**

```bash
docker compose down
docker compose up -d --build
```

- [ ] **Step 2: Verify all endpoints**

```bash
curl -s http://localhost/api/health | python3 -c "import sys,json; print('Health:', json.load(sys.stdin)['overall_status'])"
curl -s http://localhost/api/settings | python3 -c "import sys,json; d=json.load(sys.stdin); print('Settings:', d['base_currency'], d['fx_provider'])"
curl -s http://localhost/api/asset-types | python3 -c "import sys,json; d=json.load(sys.stdin); print('Asset types:', len(d['asset_types']))"
```

Expected: All endpoints return valid data.

- [ ] **Step 3: Test Settings persistence**

```bash
# Change base_currency to USD
curl -s -X PUT http://localhost/api/settings \
  -H 'Content-Type: application/json' \
  -d '{"base_currency":"USD","fx_provider":"frankfurter","health_score":{"weights":{"liquidity":0.25,"cashflow":0.15,"debt":0.15,"concentration":0.15,"staleness":0.15,"action":0.15},"status_weights":{"green":85,"yellow":55,"red":20}},"transfer_matching":{"enabled":true,"rules":[]}}' > /dev/null

# Verify it persisted
grep "base_currency" config/settings.yaml

# Revert to CNY
curl -s -X PUT http://localhost/api/settings \
  -H 'Content-Type: application/json' \
  -d '{"base_currency":"CNY","fx_provider":"frankfurter","health_score":{"weights":{"liquidity":0.25,"cashflow":0.15,"debt":0.15,"concentration":0.15,"staleness":0.15,"action":0.15},"status_weights":{"green":85,"yellow":55,"red":20}},"transfer_matching":{"enabled":true,"rules":[]}}' > /dev/null
```

Expected: `base_currency: USD` appears, then reverts to `CNY`.

- [ ] **Step 4: Open browser and verify UI**

Navigate to http://localhost/settings and verify:
- Four sections visible: General, Exchange Rate, Health Score, Transfer Matching
- Base Currency dropdown shows CNY
- Health Score weights show correct values
- Save button works

- [ ] **Step 5: Final commit**

```bash
git add -A
git status
git commit -m "feat: complete Settings page implementation" || echo "Nothing to commit"
```
