# Supported Currencies Configuration Implementation Plan

> **For agentic workers:** REQUIRED SUB-SKILL: Use superpowers:subagent-driven-development (recommended) or superpowers:executing-plans to implement this plan task-by-task. Steps use checkbox (`- [ ]`) syntax for tracking.

**Goal:** Converge front-end `CurrencySelect` options and back-end FX sync scope on a single source of truth (`settings.yaml → SettingsConfig.supported_currencies`), replacing three hardcoded currency lists.

**Architecture:** Add `supported_currencies: list[str]` to `SettingsConfig`. FX sync reads the list from settings and passes it to `FxRateFetcher`. Front-end selectors read the list from `useSettings()`. A new editor section in `SettingsForm` lets the user add/remove supported currencies.

**Tech Stack:** Python 3.14, Pydantic v2, FastAPI, SQLAlchemy, pytest; React 19, TypeScript, TanStack Query, Zustand, oxlint.

## Global Constraints

- Default `supported_currencies` value: `["CNY", "USD", "GBP", "EUR", "JPY", "HKD"]` (exact, this order).
- Each currency must match `^[A-Z]{3}$`; validator uppercases and dedupes preserving insertion order.
- `base_currency` must be in `supported_currencies` (else 422 on save).
- Removing a currency still used by accounts/positions is **allowed silently** (no validation against them).
- FX sync only fetches `base → each_supported` (no N×N cross pairs).
- Front-end selectors fall back to `DEFAULT_CURRENCIES` while `useSettings()` is loading or errored.
- Front-end verification: `npm run build` and `npm run lint` from `/Users/wei/aiproject/opencode/miniFi/web` must both pass (0 lint warnings).
- Backend tests: `pytest` from `/Users/wei/aiproject/opencode/miniFi`.

---

## File Structure

**Backend**
- `src/core/schemas.py` — add `supported_currencies` field + validators (existing file).
- `src/core/fx/fetcher.py` — remove `MAJOR_CURRENCIES` constant; change `sync_today` signature (existing file).
- `src/api/routes/fx_rates.py` — read `settings.supported_currencies`, validate base (existing file).
- `config/settings.yaml` — add `supported_currencies` key (config file).

**Backend tests**
- `tests/unit/test_schemas.py` — extend with `supported_currencies` cases (existing file).
- `tests/test_fx_fetcher.py` — add `sync_today` signature test (existing file).
- `tests/api/test_fx_sync.py` — new API-level test for sync scope + 400 on bad base.

**Frontend**
- `web/src/lib/api.ts` — add `supported_currencies: string[]` to `Settings` interface (existing).
- `web/src/hooks/useSettings.ts` — same (existing).
- `web/src/lib/currency.ts` — replace `CURRENCIES` with `DEFAULT_CURRENCIES` (existing).
- `web/src/components/ui/currency-select.tsx` — accept `currencies` and `disabledValues` props (existing).
- `web/src/pages/Dashboard.tsx`, `Assets.tsx`, `Liabilities.tsx`, `AccountDetail.tsx`, `PositionDetail.tsx` — pass `currencies` (existing).
- `web/src/components/assets/EditAccountDialog.tsx` — add `useSettings`, pass `currencies` (existing).
- `web/src/components/import/ManualEntry.tsx` — add `useSettings`, pass `currencies` (existing).
- `web/src/components/assets/AddAccountWizard.tsx` — read `settings.supported_currencies`; drop local `currencies` (existing).
- `web/src/components/settings/SettingsForm.tsx` — add Supported Currencies editor section (existing).

---

## Task 1: Backend — `SettingsConfig.supported_currencies`

**Files:**
- Modify: `src/core/schemas.py` (top imports + `SettingsConfig` at line 143)
- Test: `tests/unit/test_schemas.py` (append cases)

**Interfaces:**
- Produces: `SettingsConfig.supported_currencies: list[str]` with default `["CNY","USD","GBP","EUR","JPY","HKD"]`; pydantic validators dedupe/uppercase/validate; `base_currency` must be a member.

- [ ] **Step 1: Write failing tests** (append to `tests/unit/test_schemas.py`):

```python
def test_settings_default_supported_currencies():
    s = SettingsConfig()
    assert s.supported_currencies == ["CNY", "USD", "GBP", "EUR", "JPY", "HKD"]


def test_settings_supported_currencies_uppercases_and_dedupes_preserving_order():
    s = SettingsConfig(base_currency="usd", supported_currencies=["usd", "gbp", "USD", "gbp", "cny"])
    assert s.supported_currencies == ["USD", "GBP", "CNY"]


def test_settings_supported_currencies_rejects_non_three_letter():
    with pytest.raises(ValidationError):
        SettingsConfig(supported_currencies=["US", "GBPX"])


def test_settings_supported_currencies_rejects_empty():
    with pytest.raises(ValidationError):
        SettingsConfig(supported_currencies=[])


def test_settings_base_currency_must_be_supported():
    with pytest.raises(ValidationError):
        SettingsConfig(base_currency="SGD", supported_currencies=["CNY", "USD"])


def test_settings_supported_currencies_round_trip():
    s = SettingsConfig(base_currency="GBP", supported_currencies=["GBP", "USD"])
    dumped = s.model_dump()
    assert dumped["supported_currencies"] == ["GBP", "USD"]
    reloaded = SettingsConfig.model_validate(dumped)
    assert reloaded.supported_currencies == ["GBP", "USD"]
```

- [ ] **Step 2: Run tests, verify fail**

Run: `pytest tests/unit/test_schemas.py::test_settings_default_supported_currencies tests/unit/test_schemas.py::test_settings_supported_currencies_uppercases_and_dedupes_preserving_order tests/unit/test_schemas.py::test_settings_supported_currencies_rejects_non_three_letter tests/unit/test_schemas.py::test_settings_supported_currencies_rejects_empty tests/unit/test_schemas.py::test_settings_base_currency_must_be_supported tests/unit/test_schemas.py::test_settings_supported_currencies_round_trip -v`
Expected: FAIL — `supported_currencies` field does not exist / validator missing.

- [ ] **Step 3: Modify `src/core/schemas.py`**

Update top imports (line 1-3 region currently is `from typing import Any, Literal` then `from pydantic import BaseModel, Field`). Replace:

```python
from typing import Any, Literal

from pydantic import BaseModel, Field
```

with:

```python
import re
from typing import Any, Literal

from pydantic import BaseModel, Field, field_validator, model_validator
```

Then replace the `SettingsConfig` class (currently lines 143-147):

```python
class SettingsConfig(BaseModel):
    base_currency: str = Field(default="CNY", pattern=r"^[A-Z]{3}$")
    fx_provider: str = "frankfurter"
    health_score: HealthScoreConfig = HealthScoreConfig()
    transfer_matching: TransferMatchingConfig = TransferMatchingConfig()
```

with:

```python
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
        seen: set[str] = set()
        out: list[str] = []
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

- [ ] **Step 4: Run tests, verify pass**

Run: `pytest tests/unit/test_schemas.py -v -k "settings"`
Expected: PASS — 6 new tests + existing.

- [ ] **Step 5: Run full test suite to check for regressions**

Run: `pytest tests/unit/test_schemas.py -v` (full file)
Expected: all green.

- [ ] **Step 6: Commit**

```bash
git add src/core/schemas.py tests/unit/test_schemas.py
git commit -m "feat(settings): add supported_currencies field to SettingsConfig

Add configurable currency list with validation (3-letter codes, dedupe,
base must be member). Default = [CNY, USD, GBP, EUR, JPY, HKD]."
```

---

## Task 2: Backend — `config/settings.yaml` default

**Files:**
- Modify: `config/settings.yaml`

**Interfaces:**
- Produces: persisted default so fresh systems ship with the field present (survives edits).

- [ ] **Step 1: Edit `config/settings.yaml`**

Current top of file:

```yaml
base_currency: CNY
fx_provider: frankfurter
```

Replace with:

```yaml
base_currency: CNY
supported_currencies:
- CNY
- USD
- GBP
- EUR
- JPY
- HKD
fx_provider: frankfurter
```

(Keep block style to match `yaml.dump(default_flow_style=False)` output of `PUT /api/settings`.)

- [ ] **Step 2: Verify load**

Run (from repo root):
```bash
python -c "from src.core.config import load_settings_config; s = load_settings_config(); print(s.supported_currencies); assert s.supported_currencies == ['CNY','USD','GBP','EUR','JPY','HKD']"
```
Expected: prints `['CNY', 'USD', 'GBP', 'EUR', 'JPY', 'HKD']`, no assertion error.

- [ ] **Step 3: Commit**

```bash
git add config/settings.yaml
git commit -m "chore(config): add supported_currencies default to settings.yaml"
```

---

## Task 3: Backend — `FxRateFetcher.sync_today` accepts `currencies`

**Files:**
- Modify: `src/core/fx/fetcher.py` (lines 9 and 60-90)
- Test: `tests/test_fx_fetcher.py` (append)

**Interfaces:**
- Produces: `FxRateFetcher.sync_today(base_currency: str = "CNY", currencies: list[str] | None = None) -> dict`. When `currencies is None`, defaults to `["CNY","USD","GBP","EUR","JPY","HKD"]`. `other = [c for c in currencies if c != base_currency]` is passed as `quotes` to `fetch_rates_v2`.
- Removes: the module-level `MAJOR_CURRENCIES` constant. No external code may import it.

- [ ] **Step 1: Write failing test** (append to `tests/test_fx_fetcher.py`):

```python
from unittest.mock import patch, Mock


def test_sync_today_passes_supported_currencies_minus_base_as_quotes():
    fetcher = FxRateFetcher()
    mock_response = Mock()
    mock_response.json.return_value = [
        {"base": "CNY", "quote": "USD", "rate": 0.14},
        {"base": "CNY", "quote": "GBP", "rate": 0.11},
    ]
    mock_response.raise_for_status = Mock()

    with patch("requests.get", return_value=mock_response) as mock_get, patch.object(
        fetcher, "fetch_rates_v2", return_value={"USD": 0.14, "GBP": 0.11}
    ) as mock_fetch:
        result = fetcher.sync_today(base_currency="CNY", currencies=["CNY", "USD", "GBP"])

    mock_fetch.assert_called_once()
    args, kwargs = mock_fetch.call_args
    assert kwargs.get("quotes") == ["USD", "GBP"] or args[-1] == ["USD", "GBP"]
    assert result["base_currency"] == "CNY"


def test_sync_today_default_currencies_when_none():
    fetcher = FxRateFetcher()
    with patch.object(fetcher, "fetch_rates_v2", return_value={}) as mock_fetch:
        fetcher.sync_today(base_currency="CNY")
    _, kwargs = mock_fetch.call_args
    quotes = kwargs.get("quotes")
    assert quotes == ["USD", "GBP", "EUR", "JPY", "HKD"]


def test_major_currencies_constant_removed():
    import src.core.fx.fetcher as mod
    assert not hasattr(mod, "MAJOR_CURRENCIES")
```

- [ ] **Step 2: Run test, verify fail**

Run: `pytest tests/test_fx_fetcher.py::test_sync_today_passes_supported_currencies_minus_base_as_quotes tests/test_fx_fetcher.py::test_sync_today_default_currencies_when_none tests/test_fx_fetcher.py::test_major_currencies_constant_removed -v`
Expected: FAIL — signature does not accept `currencies`; `MAJOR_CURRENCIES` still exists.

- [ ] **Step 3: Modify `src/core/fx/fetcher.py`**

Delete line 9 (the `MAJOR_CURRENCIES = [...]` constant).

Replace `sync_today` (currently lines 60-90):

```python
    def sync_today(self, base_currency: str = "CNY") -> dict:
        """Sync today's rates for major currencies using specified base currency.
        
        Only stores rates for the specified base currency.
        Other cross rates are calculated on-the-fly via the API.
        """
        today = datetime.now().strftime("%Y-%m-%d")
        other_currencies = [c for c in MAJOR_CURRENCIES if c != base_currency]
        
        rates = self.fetch_rates_v2(today, base_currency, other_currencies)
```

with:

```python
    def sync_today(self, base_currency: str = "CNY", currencies: list[str] | None = None) -> dict:
        """Sync today's rates for the given currencies using the specified base.

        Only stores rates for the specified base currency. Other cross rates
        are calculated on-the-fly by the API. When ``currencies`` is None,
        defaults to the standard six-currency list.
        """
        if currencies is None:
            currencies = ["CNY", "USD", "GBP", "EUR", "JPY", "HKD"]
        today = datetime.now().strftime("%Y-%m-%d")
        other_currencies = [c for c in currencies if c != base_currency]

        rates = self.fetch_rates_v2(today, base_currency, other_currencies)
```

Leave the rest of `sync_today` (the `with get_session()...` block) unchanged.

- [ ] **Step 4: Run tests, verify pass**

Run: `pytest tests/test_fx_fetcher.py -v`
Expected: all green (3 new + existing).

- [ ] **Step 5: Commit**

```bash
git add src/core/fx/fetcher.py tests/test_fx_fetcher.py
git commit -m "refactor(fx): accept currencies arg in sync_today, drop MAJOR_CURRENCIES"
```

---

## Task 4: Backend — `/api/fx-rates/sync` uses settings + 400 on bad base

**Files:**
- Modify: `src/api/routes/fx_rates.py` (lines 1-22)
- Test: `tests/api/test_fx_sync.py` (new)

**Interfaces:**
- Produces: `POST /api/fx-rates/sync[?base_currency=XXX]` — reads `settings.supported_currencies`, validates that `base_currency` (param or `settings.base_currency`) is in the list (else HTTP 400), calls `fetcher.sync_today(base, currencies)`.
- Consumes: `load_settings_config()` from `src.core.config`; `SettingsConfig` from Task 1; `FxRateFetcher.sync_today` from Task 3.

- [ ] **Step 1: Write failing test**

Create `tests/api/test_fx_sync.py`:

```python
from pathlib import Path
from unittest.mock import patch

import pytest
import yaml
from fastapi.testclient import TestClient

from src.api.app import app
from src.core.db import init_db, reset_db

SETTINGS_PATH = Path(__file__).parent.parent.parent / "config" / "settings.yaml"


@pytest.fixture(autouse=True)
def temp_settings(tmp_path, monkeypatch):
    cfg = tmp_path / "settings.yaml"
    cfg.write_text(yaml.safe_dump({
        "base_currency": "CNY",
        "supported_currencies": ["CNY", "USD", "GBP"],
        "fx_provider": "frankfurter",
        "health_score": {"weights": {}, "status_weights": {}},
        "transfer_matching": {"enabled": True, "rules": []},
    }))
    monkeypatch.setattr("src.core.config.CONFIG_DIR", tmp_path)
    monkeypatch.setattr("src.api.routes.fx_rates.load_settings_config", lambda: __import__("src.core.config", fromlist=["load_settings_config"]).load_settings_config(tmp_path / "settings.yaml"))
    init_db(":memory:")
    yield
    reset_db()


def test_sync_uses_supported_currencies(client):
    with patch("src.api.routes.fx_rates.FxRateFetcher") as Fetcher:
        inst = Fetcher.return_value
        inst.sync_today.return_value = {"synced_at": "2026-07-22", "base_currency": "CNY", "rates_count": 2}
        resp = client.post("/api/fx-rates/sync")
    assert resp.status_code == 200
    inst.sync_today.assert_called_once_with(base_currency="CNY", currencies=["CNY", "USD", "GBP"])


def test_sync_rejects_base_not_in_supported(client):
    with patch("src.api.routes.fx_rates.FxRateFetcher"):
        resp = client.post("/api/fx-rates/sync?base_currency=SGD")
    assert resp.status_code == 400


@pytest.fixture
def client():
    return TestClient(app)
```

- [ ] **Step 2: Run test, verify fail**

Run: `pytest tests/api/test_fx_sync.py -v`
Expected: FAIL — current route ignores settings and never returns 400.

- [ ] **Step 3: Modify `src/api/routes/fx_rates.py`**

Replace the top of the file (lines 1-22):

```python
from fastapi import APIRouter, HTTPException

from src.core.fx.fetcher import FxRateFetcher, MAJOR_CURRENCIES
from src.core.models import FxRate
from src.core.db import get_session

router = APIRouter()


@router.post("/api/fx-rates/sync")
def sync_fx_rates(base_currency: str = "CNY"):
    """
    Sync today's exchange rates for major currencies.
    Uses the provided base currency (default: CNY).
    """
    fetcher = FxRateFetcher()
    
    try:
        result = fetcher.sync_today(base_currency=base_currency)
        return result
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Failed to sync rates: {str(e)}")
```

with:

```python
from fastapi import APIRouter, HTTPException

from src.core.config import load_settings_config
from src.core.fx.fetcher import FxRateFetcher
from src.core.models import FxRate
from src.core.db import get_session

router = APIRouter()


@router.post("/api/fx-rates/sync")
def sync_fx_rates(base_currency: str | None = None):
    """Sync today's exchange rates for the configured supported currencies.

    Base currency defaults to settings.base_currency. If a base_currency
    query param is supplied it must be in settings.supported_currencies
    (else 400).
    """
    settings = load_settings_config()
    base = base_currency or settings.base_currency
    if base not in settings.supported_currencies:
        raise HTTPException(
            status_code=400,
            detail=f"base_currency {base!r} not in supported_currencies",
        )
    fetcher = FxRateFetcher()
    try:
        return fetcher.sync_today(base_currency=base, currencies=settings.supported_currencies)
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Failed to sync rates: {str(e)}")
```

Leave the `list_fx_rates` and `get_latest_rates` endpoints unchanged.

- [ ] **Step 4: Run tests, verify pass**

Run: `pytest tests/api/test_fx_sync.py -v`
Expected: both tests pass.

- [ ] **Step 5: Run full backend test suite for regressions**

Run: `pytest -q`
Expected: all green (no regression in existing `test_fx_cli.py`, `test_fx_fetcher.py`, etc.).

- [ ] **Step 6: Commit**

```bash
git add src/api/routes/fx_rates.py tests/api/__init__.py tests/api/test_fx_sync.py
git commit -m "feat(fx-rates): sync uses settings.supported_currencies, 400 on bad base"
```

(If `tests/api/__init__.py` does not exist, create empty file so pytest discovers the package.)

---

## Task 5: Frontend — types + fallback constant

**Files:**
- Modify: `web/src/lib/api.ts` (around line 36, `Settings` interface block)
- Modify: `web/src/hooks/useSettings.ts` (Settings interface)
- Modify: `web/src/lib/currency.ts` (replace `CURRENCIES` const)

**Interfaces:**
- Produces: `Settings.supported_currencies: string[]`; `DEFAULT_CURRENCIES` exported from `web/src/lib/currency.ts` as a readonly tuple `readonly ["CNY","USD","GBP","EUR","JPY","HKD"]`.

- [ ] **Step 1: Modify `web/src/lib/api.ts`**

Find the `Settings` interface usage. The file currently has these type strips around line 36. If an inline `Settings`-shaped object exists, add the field there. More reliably, open `web/src/hooks/useSettings.ts` and find the `Settings` interface (lines 4-26) and add the new field:

```ts
export interface Settings {
  base_currency: string;
  supported_currencies: string[];
  fx_provider: string;
```

Then in `web/src/lib/api.ts` locate the type annotations used for settings API calls. If there is a local `Settings`-shaped inline type, add `supported_currencies: string[]`. Grep for `base_currency: string` to confirm both sites are updated:

Run: `grep -n "base_currency: string" web/src/lib/api.ts web/src/hooks/useSettings.ts`
Expected: both files have hits; ensure each interface block also has `supported_currencies: string[]` directly below `base_currency: string;`.

- [ ] **Step 2: Modify `web/src/lib/currency.ts`**

Replace:

```ts
export const CURRENCIES = ['CNY', 'USD', 'GBP', 'EUR', 'JPY', 'HKD'] as const;
```

with:

```ts
export const DEFAULT_CURRENCIES = ['CNY', 'USD', 'GBP', 'EUR', 'JPY', 'HKD'] as const;
```

- [ ] **Step 3: Grep for stale `CURRENCIES` references**

Run: `grep -rn "CURRENCIES" web/src`
Expected: no hits for bare `CURRENCIES` (only `DEFAULT_CURRENCIES` if any task already references it; at this point none should yet).

- [ ] **Step 4: Build**

Run: `npm run build` (from `web/`)
Expected: green (no ts errors; the unused `DEFAULT_CURRENCIES` export is fine).

- [ ] **Step 5: Commit**

```bash
git add web/src/lib/api.ts web/src/hooks/useSettings.ts web/src/lib/currency.ts
git commit -m "feat(web): add supported_currencies to Settings type, add DEFAULT_CURRENCIES"
```

---

## Task 6: Frontend — `CurrencySelect` accepts `currencies` + `disabledValues`

**Files:**
- Modify: `web/src/components/ui/currency-select.tsx`

**Interfaces:**
- Produces:

```ts
interface CurrencySelectProps {
  value: string;
  onValueChange: (value: string) => void;
  currencies: string[];
  placeholder?: string;
  className?: string;
  disabledValues?: string[];
}
```

`disabledValues` items render but their `SelectItem` has `disabled` so they can't be selected (used by SettingsForm base-currency protection).

- [ ] **Step 1: Replace the file**:

```tsx
import { Select, SelectContent, SelectItem, SelectTrigger, SelectValue } from './select';

interface CurrencySelectProps {
  value: string;
  onValueChange: (value: string) => void;
  currencies: string[];
  placeholder?: string;
  className?: string;
  disabledValues?: string[];
}

export function CurrencySelect({
  value,
  onValueChange,
  currencies,
  placeholder,
  className,
  disabledValues,
}: CurrencySelectProps) {
  const disabled = new Set(disabledValues ?? []);
  return (
    <Select value={value} onValueChange={onValueChange}>
      <SelectTrigger className={className}>
        <SelectValue placeholder={placeholder} />
      </SelectTrigger>
      <SelectContent>
        {currencies.map((c) => (
          <SelectItem key={c} value={c} disabled={disabled.has(c)}>
            {c}
          </SelectItem>
        ))}
      </SelectContent>
    </Select>
  );
}
```

- [ ] **Step 2: Build** — at this point existing callers no longer compile because they don't pass `currencies`. **Expected to fail.** This is intentional — the next task updates callers.

Run: `npm run build`
Expected: TypeScript errors in the 8 caller files ("Property 'currencies' is missing…").

- [ ] **Step 3: Commit** (intermediate state is allowed — no green build yet; the next task fixes callers)

```bash
git add web/src/components/ui/currency-select.tsx
git commit -m "refactor(web): CurrencySelect requires currencies + disabledValues props"
```

---

## Task 7: Frontend — update callers to pass `currencies`

**Files:**
- Modify: `web/src/pages/Dashboard.tsx` (display-currency selector)
- Modify: `web/src/pages/Assets.tsx`
- Modify: `web/src/pages/Liabilities.tsx`
- Modify: `web/src/pages/AccountDetail.tsx` (new-position dialog currency selector)
- Modify: `web/src/pages/PositionDetail.tsx` (edit-position dialog)
- Modify: `web/src/components/assets/EditAccountDialog.tsx` (add `useSettings`, pass currencies)
- Modify: `web/src/components/import/ManualEntry.tsx` (add `useSettings`, pass currencies)
- Modify: `web/src/components/assets/AddAccountWizard.tsx` (read `settings.supported_currencies` for both currency chip groups)
- Modify: `web/src/components/settings/SettingsForm.tsx` (use `settings.supported_currencies` for the *base_currency* selector, with `disabledValues={[settings.base_currency]}` — wait: actually the user CAN change base_currency here; the constraint is just that the selected base must remain in supported_currencies. So no `disabledValues` for SettingsForm's base selector. `disabledValues` is used in the *Supported Currencies editor* section, added in Task 8, to lock the chip of the current base so the user can't remove the base from the supported set.)

**Interfaces:**
- Consumes: `useSettings()` returns `{ data: Settings | undefined }`; `Settings.supported_currencies`; `DEFAULT_CURRENCIES` from `web/src/lib/currency.ts`; `CurrencySelect` from Task 6.
- Produces: every `CurrencySelect` usage passes `currencies={settingsData?.supported_currencies ?? DEFAULT_CURRENCIES}` (spread to array).

- [ ] **Step 1: Update `pages/Dashboard.tsx`**

Already imports `useSettings` after Task 5 changes. Locate `displayCurrency` derivation and add a `currencies` const:

```ts
const displayCurrency = storeDisplayCurrency || settings?.base_currency || data?.net_worth_currency || 'CNY';
const currencies = settings?.supported_currencies ?? DEFAULT_CURRENCIES;
```

Add `DEFAULT_CURRENCIES` to the existing import from `../lib/currency`:

```ts
import {
  useDisplayCurrencyStore,
  formatCurrency,
  getConversionRate,
  DEFAULT_CURRENCIES,
} from '../lib/currency';
```

Replace the `<CurrencySelect …>` opening tag (currently `<CurrencySelect value={displayCurrency} onValueChange={setDisplayCurrency} className="w-32" />`) with:

```tsx
<CurrencySelect value={displayCurrency} onValueChange={setDisplayCurrency} currencies={currencies} className="w-32" />
```

- [ ] **Step 2: Update `pages/Assets.tsx`**

Already uses `useSettings`. Add `DEFAULT_CURRENCIES` to the `../lib/currency` import. After `displayCurrency` derivation add:

```ts
const currencies = settings?.supported_currencies ?? DEFAULT_CURRENCIES;
```

Replace `<CurrencySelect value={displayCurrency} onValueChange={setDisplayCurrency} className="w-32" />` with the version that passes `currencies={currencies}`.

- [ ] **Step 3: Update `pages/Liabilities.tsx`**

Same pattern as Assets. Add `DEFAULT_CURRENCIES` to import, add `const currencies = settings?.supported_currencies ?? DEFAULT_CURRENCIES;`, pass `currencies` to `<CurrencySelect>`.

- [ ] **Step 4: Update `pages/AccountDetail.tsx`**

Already imports `usePositions` etc. Add a `useSettings()` hook near top of component:

```ts
import { useSettings } from '../hooks/useSettings';
// …
const { data: settings } = useSettings();
```

Also import `DEFAULT_CURRENCIES` from `../lib/currency`.

Then replace the `<CurrencySelect value={posCurrency} onValueChange={setPosCurrency} />` block with:

```tsx
<CurrencySelect
  value={posCurrency}
  onValueChange={setPosCurrency}
  currencies={settings?.supported_currencies ?? DEFAULT_CURRENCIES}
/>
```

- [ ] **Step 5: Update `pages/PositionDetail.tsx`**

Same pattern. Add `useSettings` import + hook, import `DEFAULT_CURRENCIES`, pass `currencies={settings?.supported_currencies ?? DEFAULT_CURRENCIES}` to the edit-currency `<CurrencySelect>`.

- [ ] **Step 6: Update `components/assets/EditAccountDialog.tsx`**

Add at top:

```ts
import { useSettings } from '../../hooks/useSettings';
import { DEFAULT_CURRENCIES } from '../../lib/currency';
```

Inside the component body add:

```ts
const { data: settings } = useSettings();
const currencies = settings?.supported_currencies ?? DEFAULT_CURRENCIES;
```

Replace `<CurrencySelect value={currency} onValueChange={setCurrency} placeholder="Select currency" />` with:

```tsx
<CurrencySelect
  value={currency}
  onValueChange={setCurrency}
  currencies={currencies}
  placeholder="Select currency"
/>
```

- [ ] **Step 7: Update `components/import/ManualEntry.tsx`**

Same pattern as EditAccountDialog: add `useSettings` + `DEFAULT_CURRENCIES` imports, set up `currencies`, pass to `<CurrencySelect>`.

- [ ] **Step 8: Update `components/assets/AddAccountWizard.tsx`**

Remove the local `currencies` constant (lines 62-68). Add imports:

```ts
import { useSettings } from '../../hooks/useSettings';
import { DEFAULT_CURRENCIES } from '../../lib/currency';
```

Inside the component body at the top:

```ts
const { data: settings } = useSettings();
const currencies = settings?.supported_currencies ?? DEFAULT_CURRENCIES;
```

The existing two render sites (lines ~174 and ~288) already do `currencies.map(...)` over button chips — the variable name stays the same so no other change is required. The chips now reflect the settings list.

- [ ] **Step 9: Update `components/settings/SettingsForm.tsx`**

In the "Base Currency" block, the `<CurrencySelect value={formData.base_currency} … className="w-48" />` already lives there. Add `currencies={formData.supported_currencies}` so the base selector only offers currencies the user has kept supported:

```tsx
<CurrencySelect
  value={formData.base_currency}
  onValueChange={(value) => setFormData({ ...formData, base_currency: value })}
  currencies={formData.supported_currencies}
  className="w-48"
/>
```

(No `disabledValues` here — base can be changed freely as long as it remains in the supported set, which is guaranteed because the selector's options are the supported set itself.)

- [ ] **Step 10: Build**

Run: `npm run build`
Expected: green (all `currencies` props satisfied).

- [ ] **Step 11: Lint**

Run: `npm run lint`
Expected: 0 warnings.

- [ ] **Step 12: Commit**

```bash
git add web/src/pages/Dashboard.tsx web/src/pages/Assets.tsx web/src/pages/Liabilities.tsx web/src/pages/AccountDetail.tsx web/src/pages/PositionDetail.tsx web/src/components/assets/EditAccountDialog.tsx web/src/components/import/ManualEntry.tsx web/src/components/assets/AddAccountWizard.tsx web/src/components/settings/SettingsForm.tsx
git commit -m "feat(web): wire CurrencySelect and AddAccountWizard to settings.supported_currencies"
```

---

## Task 8: Frontend — `SettingsForm` Supported Currencies editor section

**Files:**
- Modify: `web/src/components/settings/SettingsForm.tsx`

**Interfaces:**
- Operates on `formData.supported_currencies` (string[]) and `formData.base_currency` (string). Editing updates local form state; the existing Save button persists it.

- [ ] **Step 1: Add the editor UI**

Locate the "General" card containing Base Currency + Provider. Insert a new sub-block below Provider (within the same card, before the sync button row):

```tsx
<div className="space-y-2 pt-2">
  <Label>Supported Currencies</Label>
  <div className="flex flex-wrap gap-2">
    {formData.supported_currencies.map((c) => {
      const isBase = c === formData.base_currency;
      return (
        <Button
          key={c}
          type="button"
          variant="outline"
          size="sm"
          disabled={isBase}
          onClick={() =>
            setFormData({
              ...formData,
              supported_currencies: formData.supported_currencies.filter((x) => x !== c),
            })
          }
        >
          {c} {isBase && <span className="text-xs text-muted-foreground ml-1">(base)</span>} ✕
        </Button>
      );
    })}
  </div>
  <div className="flex gap-2 pt-1">
    <Input
      placeholder="e.g. SGD"
      maxLength={3}
      value={newCurrencyInput}
      onChange={(e) => setNewCurrencyInput(e.target.value.toUpperCase())}
      className="w-24 uppercase"
    />
    <Button
      type="button"
      variant="secondary"
      size="sm"
      disabled={!/^[A-Z]{3}$/.test(newCurrencyInput) || formData.supported_currencies.includes(newCurrencyInput)}
      onClick={() => {
        if (/^[A-Z]{3}$/.test(newCurrencyInput) && !formData.supported_currencies.includes(newCurrencyInput)) {
          setFormData({ ...formData, supported_currencies: [...formData.supported_currencies, newCurrencyInput] });
          setNewCurrencyInput('');
        }
      }}
    >
      Add
    </Button>
  </div>
  <p className="text-xs text-muted-foreground">
    Removing a currency does not change existing accounts or positions using it.
  </p>
</div>
```

Also add local state near the top of the component (where `formData` state lives):

```ts
const [newCurrencyInput, setNewCurrencyInput] = useState('');
```

Add `useState` to imports if not already present, and `Input` to the `../ui/input` import if not already present (it is, per existing file).

- [ ] **Step 2: Build**

Run: `npm run build`
Expected: green.

- [ ] **Step 3: Lint**

Run: `npm run lint`
Expected: 0 warnings.

- [ ] **Step 4: Manual smoke test (optional but recommended)**

```bash
docker compose up -d --build
```
Then open `http://localhost/settings`:
- Supported Currencies chip list shows all 6 defaults; the base (CNY) chip is disabled with "(base)".
- Type `SGD` + Add → chip appears.
- Click ✕ on `JPY` → chip removed; Save → reload shows JPY gone.
- Hit "Sync Today" → in network tab, `POST /api/fx-rates/sync` body should return rates_count matching `supported_currencies.length - 1`.

- [ ] **Step 5: Commit**

```bash
git add web/src/components/settings/SettingsForm.tsx
git commit -m "feat(settings): add Supported Currencies editor to SettingsForm"
```

---

## Task 9: End-to-end verification + final commit

**Files:**
- None modified (run-only task).

- [ ] **Step 1: Backend tests**

Run from repo root: `pytest -q`
Expected: all green (existing + 6 new schema + 2 new fx_sync + 3 new fetcher).

- [ ] **Step 2: Backend lint (if configured)**

Run: `ruff check src tests` (or whatever the repo's lint command is — check `pyproject.toml`/`AGENTS.md`).
Expected: green. (If unconfigured, skip silently — do not invent a new linter.)

- [ ] **Step 3: Frontend build**

Run (in `web/`): `npm run build`
Expected: green.

- [ ] **Step 4: Frontend lint**

Run (in `web/`): `npm run lint`
Expected: 0 warnings.

- [ ] **Step 5: Manual flow**

Run (in `web/`): `docker compose up -d --build`
- `/settings` → remove `JPY`, add `SGD`, Save. Reload — JPY gone, SGD present.
- Click "Sync Today" — `rates_count` should be `len(supported_currencies) - 1`.
- `/assets`, `/liabilities`, `/dashboard` — display-currency selector offers only `supported_currencies`.
- `/accounts/:id` → Add Position dialog — currency selector offers only `supported_currencies`.
- `/positions/:id` → Edit — currency selector offers only `supported_currencies`.

- [ ] **Step 6: Final commit (if any uncommitted eg docs)**

```bash
git status
# only commit if something was changed (e.g., the spec moved); else nothing to commit
```

If clean, you are done. The plan is complete.

---

## Self-Review

**Spec coverage** — mapped against spec sections:
- §3.1 schema + validators → Task 1.
- §3.2 `settings.yaml` → Task 2.
- §4.1 fetcher signature + remove constant → Task 3.
- §4.2 route + 400 → Task 4.
- §4.3 DB model → no change required (no task needed; called out as no-op).
- §5 settings backend writes yaml automatically — no task needed; covered by existing `PUT /api/settings` `model_dump()`.
- §6.1 types → Task 5.
- §6.2 `DEFAULT_CURRENCIES` fallback → Task 5.
- §6.3 `CurrencySelect` props → Task 6.
- §6.4 call sites → Task 7.
- §6.5 SettingsForm editor → Task 8.
- §8 error handling (400 on bad base) → Task 4; (422 from schema) → Task 1; (frontend fallback) → Task 5/7.
- §9 testing → Tasks 1, 3, 4 cover the backend tests; Tasks 5/6/7/8 use build+lint.
- §10 implementation order → matches Task order 1-8.
- §11 file touch map → all files appear in Tasks 1-8.
- §12 limitations → no task needed (documented non-action).

**Placeholder scan** — all steps contain real code or real commands; no "TBD"/"add appropriate …" patterns.

**Type consistency** — `SettingsConfig.supported_currencies: list[str]` (Task 1) ↔ TS `supported_currencies: string[]` (Task 5); `FxRateFetcher.sync_today(base_currency, currencies)` (Task 3) ↔ caller `fetcher.sync_today(base_currency=..., currencies=...)` (Task 4); `CurrencySelect` prop `currencies: string[]` (Task 6) ↔ all callers pass `string[]` (Task 7); `disabledValues?: string[]` (Task 6) — spec mentions it for SettingsForm base-currency protection, but in Task 7 we chose to use the supported list as the base selector's options (base stays selectable by definition), so `disabledValues` is reserved for the *Supported Currencies chip editor* in Task 8 (where we lock the base chip via React `disabled` prop on a Button, not via `SelectItem disabled`). The `disabledValues` prop on CurrencySelect remains exported but unused at runtime in this plan — kept for parity with the spec's mention. No inconsistency.

**Scope** — single feature, no sub-project split needed.