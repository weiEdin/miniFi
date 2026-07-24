# Settings Page Design

## Overview

Fix the Settings page to display system configuration from `config/settings.yaml` instead of rule thresholds. The page should allow viewing and editing base currency, exchange rate provider, health score weights, and transfer matching settings.

## Current State

- `config/settings.yaml` contains: `base_currency`, `fx_provider`, `health_score` (weights + status_weights), `transfer_matching`
- Backend has `SettingsConfig` schema in `src/core/schemas.py`
- Backend has `load_settings_config()` in `src/core/config.py`
- **Bug:** Settings page calls `/api/rules` instead of a settings endpoint
- **Bug:** No `GET /api/settings` or `PUT /api/settings` endpoints exist

## Design

### Backend

#### New file: `src/api/routes/settings.py`

```python
from fastapi import APIRouter
from src.core.config import load_settings_config
from src.core.schemas import SettingsConfig

router = APIRouter()

@router.get("/settings")
def get_settings():
    return load_settings_config().model_dump()

@router.put("/settings")
def update_settings(data: SettingsConfig):
    # Validate with schema, write to YAML
    config_path = CONFIG_DIR / "settings.yaml"
    with open(config_path, "w") as f:
        yaml.dump(data.model_dump(), f, default_flow_style=False)
    return data.model_dump()
```

#### Register in `src/api/app.py`

```python
from src.api.routes.settings import router as settings_router
app.include_router(settings_router)
```

### Frontend

#### New file: `web/src/hooks/useSettings.ts`

```typescript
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

#### Update `web/src/lib/api.ts`

```typescript
settings: {
  get: () => fetchApi('/settings'),
  update: (data: any) => fetchApi('/settings', { method: 'PUT', body: JSON.stringify(data) }),
},
```

#### Rewrite `web/src/components/settings/SettingsForm.tsx`

Four sections with card layout:

1. **General** — `base_currency` dropdown (CNY, USD, GBP, EUR)
2. **Exchange Rate** — `fx_provider` dropdown (frankfurter)

### Role of `base_currency`

`base_currency` is used for exactly three things:

1. **FX rate sync base** — `/fx-rates/sync?base_currency=...` fetches rates relative to this currency.
2. **Canonical grand-total conversion** — the backend's `total_assets`, `total_liabilities`, `net_worth`, and `cash_balance` (returned by `/api/dashboard`) are computed in `base_currency`.
3. **Default display currency** for the Assets (`/assets`) and Liabilities (`/liabilities`) overview pages.

`base_currency` is **NOT** used to force-convert the Account detail (`/accounts/:id`) or Position detail (`/positions/:id`) pages — those always display in the account's or position's own currency. Dashboard figures are also shown in the display currency (default `base_currency`); see the Assets/Liabilities design for the selector.
3. **Health Score** — Weight sliders (6 fields) + Status thresholds (3 number inputs)
4. **Transfer Matching** — Enabled toggle

Each section in a Card component. Single global "Save Changes" button at top of page.

#### Rewrite `web/src/pages/Settings.tsx`

Use `useSettings()` and `useUpdateSettings()` hooks instead of `api.rules.list()`.

### API Response Shape

```json
{
  "base_currency": "CNY",
  "fx_provider": "frankfurter",
  "health_score": {
    "weights": {
      "liquidity": 0.25,
      "cashflow": 0.15,
      "debt": 0.15,
      "concentration": 0.15,
      "staleness": 0.15,
      "action": 0.15
    },
    "status_weights": {
      "green": 85.0,
      "yellow": 55.0,
      "red": 20.0
    }
  },
  "transfer_matching": {
    "enabled": true,
    "rules": []
  }
}
```

## Files to Change

| File | Action |
|------|--------|
| `src/api/routes/settings.py` | Create |
| `src/api/app.py` | Register settings router |
| `web/src/lib/api.ts` | Add `settings.get()` and `settings.update()` |
| `web/src/hooks/useSettings.ts` | Create |
| `web/src/components/settings/SettingsForm.tsx` | Rewrite |
| `web/src/pages/Settings.tsx` | Rewrite |

## Verification

1. `docker compose up -d --build`
2. `curl http://localhost/api/settings` — returns settings JSON
3. `curl -X PUT http://localhost/api/settings -H 'Content-Type: application/json' -d '...'` — updates YAML
4. Open http://localhost/settings — shows correct sections
5. Edit a value, click Save — persists to YAML
