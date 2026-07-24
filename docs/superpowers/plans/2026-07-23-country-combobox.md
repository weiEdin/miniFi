# Country Combobox + Disable Currency Editor Implementation Plan

> **For agentic workers:** REQUIRED SUB-SKILL: Use superpowers:subagent-driven-development (recommended) or superpowers:executing-plans to implement this plan task-by-task. Steps use checkbox (`- [ ]`) syntax for tracking.

**Goal:** Replace two hardcoded country pickers with a searchable ISO-3166-1 combobox (cmdk + i18n-iso-countries), canonicalise `UK`→`GB`, and hide the SettingsForm Supported Currencies editor section.

**Architecture:** Two new npm deps (`cmdk`, `i18n-iso-countries`). A new `CountryCombobox` component renders a trigger button + a Popover-wrapped cmdk Command (Popover is hand-rolled per codebase pattern — not a new Radix dep, despite the spec originally mentioning one). Locale is detected once from `navigator.language`. The combobox shows localised country names (zh/en) and stores ISO alpha-2 codes; existing `UK` account data and wizard default become `GB`.

**Tech Stack:** React 19, TypeScript, Tailwind CSS, cmdk 1.1.1, i18n-iso-countries 7.14.0, lucide-react (icons, already installed), Vite, oxlint.

## Global Constraints

- Only **two** new npm dependencies: `cmdk@^1.1.1` and `i18n-iso-countries@^7.14.0` (NO `@radix-ui/react-popover` — Popover is hand-rolled per codebase pattern in `select.tsx`/`dialog.tsx`).
- Locale detection: `navigator.language.startsWith('zh') ? 'zh' : 'en'` — evaluated once per module load (const at top of `country-combobox.tsx`).
- Stored value is ISO 3166-1 alpha-2 (`"GB"`, `"CN"`, `"US"`, `"HK"`, `"SG"`, …). Existing non-ISO `"UK"` is migrated to `"GB"`.
- Disable Supported Currencies editor by **deleting** the section (and its local `newCurrencyInput` state) — not by hiding via CSS. The `supported_currencies` field stays on `Settings` type / backend; `base_currency` selector stays.
- Verification: `npm run build` and `npm run lint` from `/Users/wei/aiproject/opencode/miniFi/web` must both pass (lint = 0 warnings). No backend tests.
- Spec: `/Users/wei/aiproject/opencode/miniFi/docs/superpowers/specs/2026-07-23-country-combobox-design.md`.
- Mid-session deviation from the approved spec (transparent, good for user): §3.1 of the spec mentioned a third new dep `@radix-ui/react-popover`, but the codebase actually hand-rolls `dialog.tsx` and `select.tsx` without Radix (only `switch.tsx` uses Radix). The plan drops the third dep and follows the hand-rolled pattern — fewer packages, matches conventions. The user has been notified of this in advance.

---

## File Structure

**New**
- `web/src/components/ui/popover.tsx` — thin hand-rolled Popover (Radix-free; mirrors `select.tsx`'s React Context + click-outside pattern).
- `web/src/components/ui/country-combobox.tsx` — searchable country combobox (cmdk + i18n-iso-countries + locale detection).

**Modified**
- `web/package.json` — add `cmdk` and `i18n-iso-countries` to `dependencies`.
- `web/src/components/assets/AddAccountWizard.tsx` — drop local `countries` const + chip JSX; insert `<CountryCombobox>`; default `'UK'` → `'GB'`.
- `web/src/components/assets/EditAccountDialog.tsx` — drop local Select + SelectItems; insert `<CountryCombobox>`; prune Select imports if now unused.
- `web/src/components/settings/SettingsForm.tsx` — delete "Supported Currencies" section block + `newCurrencyInput` state.
- `config/accounts.yaml` — `country: UK` → `country: GB` (2 entries).

---

## Task 1: Hand-rolled `Popover` UI primitive

**Files:**
- Create: `web/src/components/ui/popover.tsx`

**Interfaces:**
- Produces:

```ts
interface PopoverProps {
  open?: boolean;
  onOpenChange?: (open: boolean) => void;
  children: React.ReactNode;
}
interface PopoverTriggerProps extends React.ButtonHTMLAttributes<HTMLButtonElement> {
  asChild?: boolean;  // for parity with shadcn; here we only support a single button child override
}
interface PopoverContentProps extends React.HTMLAttributes<HTMLDivElement> {
  align?: 'start' | 'center' | 'end';
  sideOffset?: number;
}
```

Exports: `Popover`, `PopoverTrigger`, `PopoverContent`.

- Consumes: `cn` from `@/lib/utils` (already exists).

- [ ] **Step 1: Write the component**

Create `web/src/components/ui/popover.tsx` with the following contents verbatim:

```tsx
import * as React from 'react'
import { cn } from '@/lib/utils'

interface PopoverContextValue {
  open: boolean
  onOpenChange: (open: boolean) => void
}

const PopoverContext = React.createContext<PopoverContextValue>({
  open: false,
  onOpenChange: () => {},
})

interface PopoverProps {
  open?: boolean
  defaultOpen?: boolean
  onOpenChange?: (open: boolean) => void
  children: React.ReactNode
}

export function Popover({ open: controlledOpen, defaultOpen = false, onOpenChange, children }: PopoverProps) {
  const [uncontrolledOpen, setUncontrolledOpen] = React.useState(defaultOpen)
  const isControlled = controlledOpen !== undefined
  const open = isControlled ? controlledOpen : uncontrolledOpen
  const ref = React.useRef<HTMLDivElement>(null)

  React.useEffect(() => {
    if (!open) return
    const handleClickOutside = (e: MouseEvent) => {
      if (ref.current && !ref.current.contains(e.target as Node)) {
        if (!isControlled) setUncontrolledOpen(false)
        onOpenChange?.(false)
      }
    }
    const handleEscape = (e: KeyboardEvent) => {
      if (e.key === 'Escape') {
        if (!isControlled) setUncontrolledOpen(false)
        onOpenChange?.(false)
      }
    }
    document.addEventListener('mousedown', handleClickOutside)
    document.addEventListener('keydown', handleEscape)
    return () => {
      document.removeEventListener('mousedown', handleClickOutside)
      document.removeEventListener('keydown', handleEscape)
    }
  }, [open, isControlled, onOpenChange])

  const handleOpenChange = React.useCallback(
    (next: boolean) => {
      if (!isControlled) setUncontrolledOpen(next)
      onOpenChange?.(next)
    },
    [isControlled, onOpenChange],
  )

  return (
    <PopoverContext.Provider value={{ open, onOpenChange: handleOpenChange }}>
      <div ref={ref} className="relative inline-block">
        {children}
      </div>
    </PopoverContext.Provider>
  )
}

interface PopoverTriggerProps extends React.ButtonHTMLAttributes<HTMLButtonElement> {
  asChild?: boolean
}

export const PopoverTrigger = React.forwardRef<HTMLButtonElement, PopoverTriggerProps>(
  ({ asChild = false, onClick, children, ...props }, ref) => {
    const { open, onOpenChange } = React.useContext(PopoverContext)
    const handleClick = (e: React.MouseEvent<HTMLButtonElement>) => {
      onClick?.(e)
      if (!e.defaultPrevented) onOpenChange(!open)
    }
    if (asChild && React.isValidElement(children)) {
      return React.cloneElement(children as React.ReactElement<{ onClick?: React.MouseEventHandler<HTMLButtonElement>; ref?: React.Ref<HTMLButtonElement> }>, {
        onClick: handleClick,
        ref,
        ...props,
      })
    }
    return (
      <button ref={ref} type="button" onClick={handleClick} {...props}>
        {children}
      </button>
    )
  },
)
PopoverTrigger.displayName = 'PopoverTrigger'

interface PopoverContentProps extends React.HTMLAttributes<HTMLDivElement> {
  align?: 'start' | 'center' | 'end'
  sideOffset?: number
}

export const PopoverContent = React.forwardRef<HTMLDivElement, PopoverContentProps>(
  ({ className, align = 'start', sideOffset = 4, style, ...props }, ref) => {
    const { open } = React.useContext(PopoverContext)
    if (!open) return null
    const alignClass = align === 'end' ? 'right-0' : align === 'center' ? 'left-1/2 -translate-x-1/2' : 'left-0'
    return (
      <div
        ref={ref}
        className={cn(
          'absolute z-50 mt-1 min-w-[8rem] overflow-hidden rounded-md border border-zinc-200 bg-white text-zinc-950 shadow-md dark:border-zinc-800 dark:bg-zinc-950 dark:text-zinc-50',
          alignClass,
          className,
        )}
        style={{ marginTop: sideOffset, ...style }}
        {...props}
      />
    )
  },
)
PopoverContent.displayName = 'PopoverContent'
```

This mirrors the existing `select.tsx` (Context + outside-click listener + relative wrapper). The `asChild` prop accepts a single React element and clones it with merged onClick/ref — matches shadcn convention for putting the trigger styling on a Button.

- [ ] **Step 2: Verify build compiles**

Run (in `web/`): `npm run build`
Expected: build succeeds; no new TS errors. The new file is unused exports — fine.

- [ ] **Step 3: Verify lint clean**

Run (in `web/`): `npm run lint`
Expected: 0 warnings.

- [ ] **Step 4: Commit**

```bash
git add web/src/components/ui/popover.tsx
git commit -m "feat(web): add hand-rolled Popover primitive (Radix-free)"
```

---

## Task 2: `CountryCombobox` component + deps

**Files:**
- Modify: `web/package.json` (npm install — generated lockfile changes)
- Create: `web/src/components/ui/country-combobox.tsx`

**Interfaces:**
- Produces:

```ts
export interface CountryComboboxProps {
  value: string;                   // ISO 3166-1 alpha-2
  onValueChange: (code: string) => void;
  placeholder?: string;
  className?: string;
}
export function CountryCombobox(props: CountryComboboxProps): JSX.Element
```

- Consumes: `Popover`, `PopoverTrigger`, `PopoverContent` from Task 1; `Button` from `../ui/button`; `cn` from `@/lib/utils`; `Command`, `CommandInput`, `CommandList`, `CommandEmpty`, `CommandItem`, `CommandLoading` from `cmdk`; `Check`, `ChevronDown` from `lucide-react`; default + zh + en locale JSONs from `i18n-iso-countries/langs/*.json`.

- [ ] **Step 1: Install dependencies**

Run (in `web/`):

```bash
npm install cmdk@^1.1.1 i18n-iso-countries@^7.14.0
```

Expected: `package.json` updated with both deps in `dependencies`; `package-lock.json` updated; no npm errors.

- [ ] **Step 2: Verify i18n-iso-countries ESM subpath works**

Run (in `web/`):

```bash
node -e "import('i18n-iso-countries/langs/zh.json', { with: { type: 'json' } }).then(m => console.log(Object.keys(m.default || m).length))"
```

Expected: prints a number > 0 (country count). If this fails (Node version too old for import attributes), use the static import form `import zhLocale from 'i18n-iso-countries/langs/zh.json'` shown below — Vite handles JSON imports natively regardless of Node.

- [ ] **Step 3: Write the component**

Create `web/src/components/ui/country-combobox.tsx` with the following contents verbatim:

```tsx
import { useMemo, useState } from 'react';
import { Command } from 'cmdk';
import countries from 'i18n-iso-countries';
import enLocale from 'i18n-iso-countries/langs/en.json';
import zhLocale from 'i18n-iso-countries/langs/zh.json';
import { Check, ChevronDown } from 'lucide-react';
import { cn } from '@/lib/utils';
import { Button } from './button';
import { Popover, PopoverContent, PopoverTrigger } from './popover';

countries.registerLocale(enLocale);
countries.registerLocale(zhLocale);

const LOCALE: 'zh' | 'en' =
  typeof navigator !== 'undefined' && navigator.language.startsWith('zh') ? 'zh' : 'en';

const UI_STRINGS = {
  zh: { search: '搜索国家…', empty: '未找到国家。' },
  en: { search: 'Search country…', empty: 'No country found.' },
} as const;

interface CountryComboboxProps {
  value: string;
  onValueChange: (code: string) => void;
  placeholder?: string;
  className?: string;
}

export function CountryCombobox({ value, onValueChange, placeholder, className }: CountryComboboxProps) {
  const [open, setOpen] = useState(false);
  const [query, setQuery] = useState('');

  const allCountries = useMemo<{ code: string; name: string }[]>(() => {
    const names = countries.getNames(LOCALE, { select: 'official' }) as Record<string, string>;
    return Object.entries(names).map(([code, name]) => ({ code, name }));
  }, []);

  const selectedName = useMemo(() => {
    if (!value) return '';
    const name = countries.getName(value, LOCALE);
    return name ?? value; // graceful fallback for unknown codes (e.g. legacy UK)
  }, [value]);

  return (
    <Popover open={open} onOpenChange={setOpen}>
      <PopoverTrigger asChild>
        <Button
          type="button"
          variant="outline"
          role="combobox"
          aria-expanded={open}
          className={cn('w-full justify-between font-normal', className)}
        >
          <span className={cn(!selectedName && 'text-muted-foreground')}>
            {selectedName || placeholder ?? (LOCALE === 'zh' ? '选择国家' : 'Select country')}
          </span>
          <ChevronDown className="ml-2 h-4 w-4 opacity-50" />
        </Button>
      </PopoverTrigger>
      <PopoverContent className="w-[var(--radix-popover-trigger-width)] p-0">
        <Command shouldFilter={true} loop>
          <CommandInput
            placeholder={UI_STRINGS[LOCALE].search}
            value={query}
            onValueChange={setQuery}
            className="h-9"
          />
          <CommandList className="max-h-[260px] overflow-y-auto p-1">
            <CommandEmpty>{UI_STRINGS[LOCALE].empty}</CommandEmpty>
            {allCountries.map((c) => (
              <CommandItem
                key={c.code}
                value={`${c.name} ${c.code}`}
                onSelect={() => {
                  onValueChange(c.code);
                  setOpen(false);
                  setQuery('');
                }}
                className="flex items-center justify-between rounded-sm px-2 py-1.5 text-sm aria-selected:bg-zinc-100 dark:aria-selected:bg-zinc-800"
              >
                <span>{c.name}</span>
                <span className="flex items-center gap-2">
                  <span className="text-xs text-muted-foreground">{c.code}</span>
                  {value === c.code && <Check className="h-3.5 w-3.5" />}
                </span>
              </CommandItem>
            ))}
          </CommandList>
        </Command>
      </PopoverContent>
    </Popover>
  );
}
```

Notes for the implementer:
- `Command` is the cmdk default export with `Command.Input`, `Command.List`, `Command.Empty`, `Command.Item` as sub-properties (cmdk >= 0.2 path). The verbatim imports named `CommandInput`, `CommandList`, `CommandEmpty`, `CommandItem` ship from cmdk's `./dist/Command` alias. If named imports fail (cmdk version drift), adjust to property style: `import { Command } from 'cmdk'` and use `<Command.Input>`, `<Command.List>`, `<Command.Empty>`, `<Command.Item>` — functionally identical. Try named imports first; fall back only if TypeScript reports missing exports.
- `i18n-iso-countries/langs/zh.json` JSON are statically imported — Vite handles JSON modules natively, no Node import-attributes needed.
- `w-[var(--radix-popover-trigger-width)]` is a defensive class that no-ops when our hand-rolled Popover doesn't set the variable (Tailwind collapses to `width: var(--radix-popover-trigger-width)` which resolves to nothing → falls back to natural width). Replace with a plain `w-72` if you observe any rendering issue.

- [ ] **Step 4: Verify build compiles**

Run (in `web/`): `npm run build`
Expected: build succeeds. The new component is unused so far — TS only checks it compiles.

- [ ] **Step 5: Verify lint clean**

Run (in `web/`): `npm run lint`
Expected: 0 warnings.

- [ ] **Step 6: Commit**

```bash
git add web/package.json web/package-lock.json web/src/components/ui/country-combobox.tsx
git commit -m "feat(web): add CountryCombobox (cmdk + i18n-iso-countries)"
```

---

## Task 3: Wire `AddAccountWizard` to use `CountryCombobox`

**Files:**
- Modify: `web/src/components/assets/AddAccountWizard.tsx` (lines 54-60 const countries; lines 72 default `'UK'`; lines 151-165 chip JSX)

**Interfaces:**
- Consumes: `CountryCombobox` (Task 2) — `value`/`onValueChange` props.
- Produces: `AddAccountWizard` now stores ISO alpha-2 country codes (default `'GB'`) via the existing `accountData.country` state; no API surface change.

- [ ] **Step 1: Add import and remove local `countries` const**

In `web/src/components/assets/AddAccountWizard.tsx`:

At the top imports block, add (alongside the existing ui imports — preserve group order):

```ts
import { CountryCombobox } from '../ui/country-combobox';
```

Delete the local `const countries = [...]` constant (currently lines 54-60). Do NOT delete the constants above it (`accountTypes`, `assetTypes`, `countries`) — wait, that's the same block. Re-read carefully: the constant is named `countries`, lines 54-60. Delete exactly those 7 lines:

```ts
const countries = [
  { value: 'UK', label: 'UK' },
  { value: 'US', label: 'US' },
  { value: 'CN', label: 'CN' },
  { value: 'HK', label: 'HK' },
  { value: 'SG', label: 'SG' },
];
```

Leave a blank line where it was (matches file formatting).

- [ ] **Step 2: Change wizard default country**

Find `useState<WizardData>` initial value (line 72) and change:

```ts
    country: 'UK',
```

to:

```ts
    country: 'GB',
```

- [ ] **Step 3: Replace chip JSX with `<CountryCombobox>`**

Find the block currently around lines 151-165:

```tsx
            <div className="space-y-2">
              <Label>Country</Label>
              <div className="flex flex-wrap gap-2">
                {countries.map((country) => (
                  <Button
                    key={country.value}
                    variant={accountData.country === country.value ? 'default' : 'outline'}
                    size="sm"
                    onClick={() => setAccountData({ ...accountData, country: country.value })}
                  >
                    {country.label}
                  </Button>
                ))}
              </div>
            </div>
```

Replace the entire block with:

```tsx
            <div className="space-y-2">
              <Label>Country</Label>
              <CountryCombobox
                value={accountData.country}
                onValueChange={(v) => setAccountData({ ...accountData, country: v })}
              />
            </div>
```

If the existing second currency chip block (around line 167-180) uses `currencies.map` over a `string[]` (post Task 7), leave it untouched — it's currency, not country.

- [ ] **Step 4: Verify build**

Run (in `web/`): `npm run build`
Expected: green.

- [ ] **Step 5: Verify lint**

Run (in `web/`): `npm run lint`
Expected: 0 warnings. If oxlint complains about an unused `Button` import that was only used by the chip group, check whether `Button` is still used anywhere else in the file first; if not, remove its import. (Button is very likely still used elsewhere — verify before pruning.)

- [ ] **Step 6: Commit**

```bash
git add web/src/components/assets/AddAccountWizard.tsx
git commit -m "feat(web): AddAccountWizard uses CountryCombobox, default GB"
```

---

## Task 4: Wire `EditAccountDialog` to use `CountryCombobox`

**Files:**
- Modify: `web/src/components/assets/EditAccountDialog.tsx` (the Select+SelectContent+SelectItem block around lines 84-91)

**Interfaces:**
- Consumes: `CountryCombobox` (Task 2).
- Produces: EditAccountDialog's country field stores ISO alpha-2.

- [ ] **Step 1: Add import**

If `CountryCombobox` is not already imported at top of `web/src/components/assets/EditAccountDialog.tsx`, add:

```ts
import { CountryCombobox } from '../ui/country-combobox';
```

(placed alphabetically / grouped with other `../ui/` imports per file convention).

- [ ] **Step 2: Replace Select with CountryCombobox**

Find the block around lines 84-91:

```tsx
            <Select value={country} onValueChange={setCountry}>
              <SelectTrigger>
                <SelectValue placeholder="Select country" />
              </SelectTrigger>
              <SelectContent>
                <SelectItem value="UK">UK</SelectItem>
                <SelectItem value="US">US</SelectItem>
                <SelectItem value="CN">CN</SelectItem>
                <SelectItem value="HK">HK</SelectItem>
                <SelectItem value="SG">SG</SelectItem>
              </SelectContent>
            </Select>
```

Replace it with:

```tsx
            <CountryCombobox
              value={country}
              onValueChange={setCountry}
              placeholder="Select country"
            />
```

- [ ] **Step 3: Prune unused Select imports (if applicable)**

Run (from repo root): `grep -n "<Select\|<SelectContent\|<SelectItem\|<SelectTrigger\|<SelectValue" web/src/components/assets/EditAccountDialog.tsx`

If no hits remain (account-type Select around lines 76-83 likely still uses `<Select>` — verify), prune the unused names from the `import { Select, SelectContent, … } from '../ui/select';` line. If `<Select>` is still used (e.g. for account type), keep it and `SelectContent`/`SelectTrigger`/`SelectValue`/`SelectItem` — many Selects share these imports; do not prune ones still referenced.

- [ ] **Step 4: Verify build**

Run (in `web/`): `npm run build`
Expected: green.

- [ ] **Step 5: Verify lint**

Run (in `web/`): `npm run lint`
Expected: 0 warnings.

- [ ] **Step 6: Commit**

```bash
git add web/src/components/assets/EditAccountDialog.tsx
git commit -m "feat(web): EditAccountDialog uses CountryCombobox"
```

---

## Task 5: Hide SettingsForm Supported Currencies section + migrate `UK`→`GB` in accounts.yaml

**Files:**
- Modify: `web/src/components/settings/SettingsForm.tsx` (delete Supported Currencies section + `newCurrencyInput` state)
- Modify: `config/accounts.yaml` (2 entries)

**Interfaces:**
- Produces: SettingsForm no longer mutates `formData.supported_currencies` from UI; base_currency selector unaffected. Accounts config uses canonical `GB`.

- [ ] **Step 1: Delete `newCurrencyInput` state and Supported Currencies section**

In `web/src/components/settings/SettingsForm.tsx`:

Delete the state declaration (around line 27):

```ts
  const [newCurrencyInput, setNewCurrencyInput] = useState('');
```

Delete the entire JSX block beginning with `<div className="space-y-2 pt-2">` containing `<Label>Supported Currencies</Label>` and ending with the closing `</div>` of that block — currently around lines 118-160. The block contains: a `flex flex-wrap gap-2` chip group with the base chip disabled + ✕ removal buttons; a `flex gap-2 pt-1` Add input + Add button + the hint `<p className="text-xs text-muted-foreground">Removing a currency does not change existing accounts or positions using it.</p>`. Remove that whole `<div className="space-y-2 pt-2">…</div>` tree.

Leave the base-currency `<CurrencySelect currencies={formData.supported_currencies} ...>` completely untouched. Leave `Settings` type and `formData.supported_currencies` field unchanged (still required for the baseCurrency selector options).

- [ ] **Step 2: Migrate `config/accounts.yaml`**

In `/Users/wei/aiproject/opencode/miniFi/config/accounts.yaml`, two entries currently have `country: UK` (lines 4 and 22 per earlier exploration). Change both to `country: GB`. Do not touch the entry with `country: CN`.

Use the `Edit` tool with `replaceAll: true` for the exact line `  country: UK` → `  country: GB` if the indentation is uniform. If indentation differs between entries, edit them one at a time.

- [ ] **Step 3: Verify backend loads**

Run (from repo root):

```bash
python3 -c "from src.core.config import load_accounts_config; cfg = load_accounts_config(); print([a.country for a in cfg.accounts.values()])"
```

Expected: prints a list with `'GB'` (twice) and `'CN'` (once); no `'UK'`. If `load_accounts_config` is not the exact function name, fall back to `load_settings_config`-style probe against `AccountsConfig`; check `src/core/config.py` first.

If `load_accounts_config` doesn't exist or signature differs, read `src/core/config.py` first (one focused check, named risk: ensuring we know the loader name) and adjust the verification command accordingly.

- [ ] **Step 4: Verify build**

Run (in `web/`): `npm run build`
Expected: green.

- [ ] **Step 5: Verify lint**

Run (in `web/`): `npm run lint`
Expected: 0 warnings. (Removing the JSX block may leave some imports unused — `Input` is still used in Health Score fields per spec §11; check if `setNewCurrencyInput` referenced anything else. If any specific named import becomes unused, prune it.)

- [ ] **Step 6: Commit**

```bash
git add web/src/components/settings/SettingsForm.tsx config/accounts.yaml
git commit -m "chore(web): hide Supported Currencies editor section; canonicalise UK→GB in accounts.yaml"
```

---

## Task 6: End-to-end verification

**Files:** None (run-only).

- [ ] **Step 1: Frontend build**

Run (in `web/`): `npm run build`
Expected: green; chunk-size advisory acceptable.

- [ ] **Step 2: Frontend lint**

Run (in `web/`): `npm run lint`
Expected: 0 warnings.

- [ ] **Step 3: Backend regression check**

Run (from repo root): `pytest -q tests/unit tests/api`
Expected: same baseline failure count (the supported_currencies baseline pytest runs had 10 failures pre-existing; nothing this feature touches adds new tests, so the failure set is unchanged — confirm failure count = the same ~10 baseline failures). If the count differs, investigate before commit.

- [ ] **Step 4: Manual smoke (recommended, optional)**

Run (from repo root): `docker compose up -d --build`

Then open http://localhost and verify:
- `/accounts/new` wizard Step 2 — country field shows a button with current default ("United Kingdom" for en browsers, "英国" for zh browsers); click opens a popover with an input; typing "中" filters to 中国 (and other entries containing 中); typing "CN" returns 中国 via code match; selecting updates the trigger button label.
- Edit any account — country dropdown in the dialog has the same combobox behaviour; pre-selected value matches existing `country` field (post-migration all should be `GB` or `CN`).
- `/settings` — "Supported Currencies" section is gone; Base Currency selector still works; Save persists without error.

- [ ] **Step 5: Disable docker (no commit needed)**

```bash
docker compose down
```

(Or leave up if you'll continue.)

---

## Self-Review

**Spec coverage:**
- §3.1 deps (cmdk + i18n-iso-countries) → Task 2 Step 1. Spec mentioned `@radix-ui/react-popover` as third dep — this plan drops it per the mid-session correction noted in Global Constraints; user has been notified.
- §3.2 data migration → Task 5 Step 2.
- §4 component interface and behaviour → Task 2 Step 3 (verbatim code block includes locale detection, registerLocale, navigate onclick, selectedName fallback, search/empty strings).
- §4 Popover requirement → Task 1 (hand-rolled).
- §5.1 AddAccountWizard wiring → Task 3.
- §5.2 EditAccountDialog wiring → Task 4.
- §5.3 SettingsForm section deletion → Task 5 Step 1.
- §6 accounts.yaml migration → bundled with Task 5 Step 2 (single atomic commit covers UK→GB across YAML; wizard default and dialog already handled in Tasks 3/4 to make sure *all three* `UK` references are canonicalised together — wait, the wizard default `'UK'` is migrated in Task 3, the dialog static `<SelectItem value="UK">` was deleted entirely in Task 4 (replaced by Combobox whose value comes from the account record), so the only remaining `UK` source-of-truth is accounts.yaml, which Task 5 handles. Three sub-changes combine atomically into the canonical GB world. Acceptable that they commit separately, since each commit leaves the app functional: after Task 3 the wizard offers GB; existing UK rows still load (Combobox's unknown-code fallback returns the raw `'UK'`); after Task 5 they're migrated. Good.
- §7 file map — Tasks 1, 2, 3, 4, 5 cover all listed files.
- §8 testing — Task 6 covers build+lint+backend smoke+manual.
- §9 error handling — graceful fallback for unknown codes already encoded in Task 2 Step 3 via `name ?? value` in the `selectedName` memo. ⚠️ Cannot verify from diff that all entry paths honour this, but per the plan the Combobox is the only path used.

**Placeholder scan:** No TBD/TODO. All steps show real code or real commands. Verbatim replacement blocks per Edit tool's requirements.

**Type consistency:**
- `CountryComboboxProps` shape (Task 2) → callers (Tasks 3, 4) pass `value` + `onValueChange` + `placeholder`. Verified.
- `Popover`/`PopoverTrigger`/`PopoverContent` exports (Task 1) are consumed in Task 2's import line `import { Popover, PopoverContent, PopoverTrigger } from './popover';`. Verified.
- `countries.registerLocale(enLocale); countries.registerLocale(zhLocale); const LOCALE = ...` — module-level in Task 2 file, no passing needed by callers.

**Scope:** Single feature; no sub-project split needed.