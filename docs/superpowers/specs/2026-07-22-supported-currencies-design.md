# Supported Currencies Configuration Design

**Date:** 2026-07-22
**Status:** Approved (verbal) — pending spec self-review
**Scope:** Single-feature change; no DB migration, no new API endpoints.

---

## 1. Motivation

miniFi front-end `CurrencySelect` and the back-end FX sync currently share the same hardcoded list of six currencies (`CNY, USD, GBP, EUR, JPY, HKD`). The list lives in three places:

- `web/src/components/ui/currency-select.tsx` (front-end selector options)
- `src/core/fx/fetcher.py` `MAJOR_CURRENCIES` (FX sync scope)
- `web/src/lib/currency.ts` `CURRENCIES` (front-end fallback)

Adding or removing a currency requires editing code in three places and risks the selector and FX sync drifting out of sync (e.g., a currency selectable in the UI but never fetched, or fetched but never selectable). This change converges both on a single source of truth: `config/settings.yaml → SettingsConfig.supported_currencies`.

## 2. Goals / Non-Goals

**Goals**
- Make `supported_currencies` configurable in `config/settings.yaml`, editable via the Settings page.
- Drive the FX sync fetch scope from `settings.supported_currencies`.
- Drive every front-end `CurrencySelect` options from `settings.supported_currencies`.
- Keep behaviour unchanged for the default 6-currency list.

**Non-Goals**
- Two-pair (N×N) FX cross rate sync — out of scope; only `base → each` is synced (confirmed).
- Validating that `supported_currencies` is a superset of every account/position `currency` at save time — out of scope (silent allow; UI keeps showing legacy currencies). Tracked as a future task.
- New `/api/currencies` endpoint — out of scope; selectors read `useSettings()`.

## 3. Configuration Layer

### 3.1 `SettingsConfig` (`src/core/schemas.py`)

Add a `supported_currencies` field and validator:

```python
import re
from pydantic import BaseModel, Field, field_validator

class SettingsConfig(BaseModel):
    base_currency: str = Field(default="CNY", pattern=r"^[A-Z]{3}$")
    supported_currencies: list[str] = Field(
        default_factory=lambda: ["CNY", "USD", "GBP", "EUR", "JPY", "HKD"]
    )
    fx_provider: str = "frankfurter"
    health_score: HealthScoreConfig = HealthScoreConfig()
    transfer_matching: TransferMatchingConfig = TransferMatchingConfig()

    @field_validator("supported_currencies")
    @classmethod
    def _validate_currencies(cls, v: list[str]) -> list[str]:
        seen, out = set(), []
        for c in v:
            c = c.upper()
            if re.fullmatch(r"[A-Z]{3}", c) and c not in seen:
                seen.add(c)
                out.append(c)
        if not out:
            raise ValueError("supported_currencies must not be empty")
        return out

    @model_validator(mode="after")
    def _base_must_be_supported(self) -> "SettingsConfig":
        if self.base_currency not in self.supported_currencies:
            raise ValueError(
                f"base_currency {self.base_currency!r} must be one of supported_currencies"
            )
        return self
```

Rules:
- Each item uppercased, must match `^[A-Z]{3}$`.
- Duplicates removed; insertion order preserved.
- Empty list → 422.
- `base_currency` must be present in `supported_currencies` → 422 otherwise.

### 3.2 `config/settings.yaml`

Add the field with the default list (idempotent — `load_settings_config` rewrites missing keys via existing behaviour):

```yaml
base_currency: CNY
supported_currencies: [CNY, USD, GBP, EUR, JPY, HKD]
fx_provider: frankfurter
# ... rest unchanged
```

## 4. FX Sync Layer

### 4.1 `src/core/fx/fetcher.py`

- **Remove** the module-level `MAJOR_CURRENCIES = [...]` constant.
- **Change signature** of `sync_today`:

  ```python
  def sync_today(self, base_currency: str = "CNY", currencies: list[str] | None = None) -> dict:
      if currencies is None:
          currencies = ["CNY", "USD", "GBP", "EUR", "JPY", "HKD"]
      today = datetime.now().strftime("%Y-%m-%d")
      other = [c for c in currencies if c != base_currency]
      rates = self.fetch_rates_v2(today, base_currency, other)
      # ... rest unchanged
  ```

  The default keeps the function callable in isolation (tests, CLI) without forcing callers to pass currencies.

- `FxRateFetcher` callers (CLI `fx sync`) update to pass `settings.supported_currencies` when available.

### 4.2 `src/api/routes/fx_rates.py`

```python
from src.core.config import load_settings_config

@router.post("/api/fx-rates/sync")
def sync_fx_rates(base_currency: str | None = None):
    settings = load_settings_config()
    base = base_currency or settings.base_currency
    fetcher = FxRateFetcher()
    return fetcher.sync_today(base_currency=base, currencies=settings.supported_currencies)
```

- The optional `base_currency` query param remains (used by Settings page); if omitted, falls back to `settings.base_currency`. If the caller passes a `base_currency` **not** in `settings.supported_currencies`, the route raises 400 Bad Request (caller error — the base must be part of the supported set). The schema-level `_base_must_be_supported` validator doesn't fire here because we never construct a new `SettingsConfig` for sync; the route checks `if base not in settings.supported_currencies: raise HTTPException(400, ...)`.
- Sync scope is always `settings.supported_currencies` (the user cannot widen the scope via query param — they edit `settings.yaml` instead).

### 4.3 DB model

No change. `FxRate` rows continue to store `base → each_supported` pairs only.

## 5. Settings Backend

`PUT /api/settings` already serializes the full `SettingsConfig` via `model_dump()` and writes YAML. No change required beyond the schema (§3.1) — `supported_currencies` flows through automatically.

## 6. Front-End

### 6.1 Types

`web/src/lib/api.ts` and `web/src/hooks/useSettings.ts` `Settings` interface:

```ts
export interface Settings {
  base_currency: string;
  supported_currencies: string[];
  fx_provider: string;
  // ... rest unchanged
}
```

### 6.2 Fallback constant

`web/src/lib/currency.ts`:

```ts
export const DEFAULT_CURRENCIES = ['CNY', 'USD', 'GBP', 'EUR', 'JPY', 'HKD'] as const;
```

Used when `useSettings()` has not loaded yet (initial render, error state) to avoid blocking selectors. Once settings load, the supported list takes over.

### 6.3 `CurrencySelect` (`web/src/components/ui/currency-select.tsx`)

Change from internal constant to a required prop:

```tsx
interface CurrencySelectProps {
  value: string;
  onValueChange: (value: string) => void;
  currencies: string[];          // NEW — required
  placeholder?: string;
  className?: string;
  disabledValues?: string[];     // optional — used by SettingsForm to lock base_currency
}
```

Renders one `SelectItem` per `currencies` entry. `disabledValues` items render but are not selectable (for SettingsForm base-currency protection).

### 6.4 Call sites

Every existing caller of `CurrencySelect` is updated to pass `currencies`:

| File | currencies source |
|------|-------------------|
| `pages/Dashboard.tsx` | `settings?.supported_currencies ?? DEFAULT_CURRENCIES` |
| `pages/Assets.tsx` | same |
| `pages/Liabilities.tsx` | same |
| `pages/AccountDetail.tsx` | same (new position dialog) |
| `pages/PositionDetail.tsx` | same (edit position dialog) |
| `components/assets/EditAccountDialog.tsx` | same (edit account dialog) |
| `components/import/ManualEntry.tsx` | same |
| `components/settings/SettingsForm.tsx` (base_currency) | `settings.supported_currencies` (full access; current base disabled via `disabledValues={[settings.base_currency]}` when editing) |

For completeness, the button-group currency picker in `components/assets/AddAccountWizard.tsx` is also switched to read `settings.supported_currencies` (removing its local `currencies` constant).

All callers already use `useSettings()` except `EditAccountDialog` and `ManualEntry`; those two gain a `useSettings()` call.

### 6.5 SettingsForm: Supported Currencies editor

Add a new section below Base Currency in the General card:

- Display each supported currency as a toggle chip.
- Existing base currency chip is **disabled** (cannot remove the base).
- An input (`^[A-Z]{3}$`) + "Add" button lets the user add a new currency.
- Removing a currency simply removes it from `formData.supported_currencies` and re-renders.
- The existing "Save Changes" button persists the entire Settings (no new save path).
- Removing a currency that some account/position uses is **allowed** (silent); a small muted hint reads "Removing a currency does not change existing accounts or positions using it." This matches the user's decision.

## 7. Data Flow

```
settings.yaml ──load──> SettingsConfig ──┬── /api/settings ──> useSettings ──> CurrencySelect currencies
                                          │                                  ──> AddAccountWizard currency chips
                                          │                                  ──> SettingsForm editor
                                          └── /api/fx-rates/sync ──> fetcher.sync_today(base, supported_currencies)
```

Single source of truth: `settings.yaml`. Both the selector options and the FX sync scope read the same in-memory `SettingsConfig` instance.

## 8. Error Handling

| Case | Behaviour |
|------|----------|
| `supported_currencies` empty | 422 from Pydantic |
| Item not `^[A-Z]{3}$` | 422 |
| `base_currency` not in `supported_currencies` | 422 |
| Save with a removed currency that's still in use | Allowed (silent); no validation against accounts/positions |
| `useSettings()` loading / errored | Selector falls back to `DEFAULT_CURRENCIES`; FX sync still uses server-side settings (unaffected) |
| Frankfurter API fails for a subset | Existing behaviour — `sync_today` raises and the endpoint returns 500; partial success is not persisted (unchanged) |

## 9. Testing

### 9.1 Backend

`tests/unit/test_settings_schema.py` (new):
- Default list equals `["CNY","USD","GBP","EUR","JPY","HKD"]`.
- Lowercase items → uppercased.
- Duplicates → deduped, insertion order preserved.
- Empty list → ValidationError.
- Bad pattern `("US", "USDX")` → ValidationError.
- `base_currency` not in `supported_currencies` → ValidationError.
- Round-trip: `model_validate(yaml).model_dump()` preserves the field.

`tests/api/test_fx_sync.py` (extend existing, or new):
- `fetcher.sync_today(base="CNY", currencies=["CNY","USD","GBP"])` — mock `fetch_rates_v2`; assert it was called with `quotes=["USD","GBP"]` and that 2 rows are written.
- `POST /api/fx-rates/sync` end-to-end with a temp `settings.yaml` containing `supported_currencies: [CNY, USD, GBP]`; assert DB rows are `CNY→USD` and `CNY→GBP` only.
- `POST /api/fx-rates/sync?base_currency=SGD` with `SGD` not in `supported_currencies` → 400.

### 9.2 Frontend

- `npm run build` (tsc) — confirms the new `currencies` prop is passed everywhere.
- `npm run lint` — oxlint clean.

No new front-end unit-test framework is introduced.

## 10. Implementation Order

1. Schema + validator (`schemas.py`).
2. `config/settings.yaml` add default.
3. `fetcher.py` signature + remove constant.
4. `fx_rates.py` read settings.
5. Backend tests (run green).
6. `api.ts` + `useSettings.ts` types.
7. `currency.ts` `DEFAULT_CURRENCIES`.
8. `currency-select.tsx` prop change.
9. Update 8 call sites + `AddAccountWizard`.
10. SettingsForm: supported-currencies editor section.
11. `npm run build` + `npm run lint` green.

## 11. Files Touch Map

| File | Change |
|------|--------|
| `src/core/schemas.py` | add field, validators |
| `src/core/fx/fetcher.py` | remove `MAJOR_CURRENCIES`, update `sync_today` signature |
| `src/api/routes/fx_rates.py` | read settings, pass currencies |
| `config/settings.yaml` | add `supported_currencies` |
| `web/src/lib/api.ts` | add `supported_currencies` to `Settings` |
| `web/src/hooks/useSettings.ts` | same |
| `web/src/lib/currency.ts` | export `DEFAULT_CURRENCIES`; drop unused `CURRENCIES` constant |
| `web/src/components/ui/currency-select.tsx` | accept `currencies` prop |
| `web/src/pages/Dashboard.tsx` | pass `currencies` |
| `web/src/pages/Assets.tsx` | pass `currencies` |
| `web/src/pages/Liabilities.tsx` | pass `currencies` |
| `web/src/pages/AccountDetail.tsx` | pass `currencies` |
| `web/src/pages/PositionDetail.tsx` | pass `currencies` |
| `web/src/components/assets/EditAccountDialog.tsx` | add `useSettings`, pass `currencies` |
| `web/src/components/import/ManualEntry.tsx` | add `useSettings`, pass `currencies` |
| `web/src/components/assets/AddAccountWizard.tsx` | read `settings.supported_currencies`; drop local `currencies` |
| `web/src/components/settings/SettingsForm.tsx` | Supported Currencies editor section |

## 12. Limitations / Future Work

- **Orphan-currency conflict**: removing a currency from `supported_currencies` while accounts/positions still use it is allowed silently. Future task: surface a warning in SettingsForm listing the affected accounts/positions; optionally offer re-currency migration.
- **Cross-rate sync**: only `base → each` is synced; cross-currency conversions rely on the existing `/api/fx-rates/latest` common-base derivation. A future task could sync N×N pairs if lookups become a bottleneck.