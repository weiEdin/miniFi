# Searchable Country Combobox + Disable Currency Editor Design

**Date:** 2026-07-23
**Status:** Approved (verbal) — pending spec self-review
**Scope:** UI-only feature; no backend change.

---

## 1. Motivation

miniFi's two country pickers (`AddAccountWizard` chip group, `EditAccountDialog` Select) hardcode five countries (`UK / US / CN / HK / SG`) as buttons or `<SelectItem>`s. Searching 180+ ISO countries through a chip group is impractical, and `UK` is non-ISO (canonical is `GB`). Selecting a country the chips don't list — or finding one in a long alphabetic list — requires the user to scroll manually.

At the same time, the Settings page's "Supported Currencies" editor (added in the supported_currencies feature) lets the user add/remove currencies, but this version intentionally freezes the supported set to match `settings.yaml`. The edit UX should be hidden.

## 2. Goals / Non-Goals

**Goals**
- Replace the two country pickers (AddAccountWizard, EditAccountDialog) with a single searchable, keyboard-navigable combobox component backed by the ISO 3166-1 country list.
- Display country names localised to the browser language (zh↔en, fallback en).
- Store ISO alpha-2 codes; canonicalise existing `UK` data to `GB`.
- Hide the SettingsForm "Supported Currencies" editor section (entire block + its local state) per the freeze decision. The `base_currency` selector stays.

**Non-Goals**
- Multi-country picker (single-select only).
- Editing `supported_currencies` via SettingsForm (deferred — section is hidden, not re-engineered).
- Migrating currency picker (`CurrencySelect`) to `cmdk` — explicitly out of scope this round.
- Per-user preferred-language field — locale follows browser language.
- Translation for currencies or any other UI text outside the country list.

## 3. Architecture

```
i18n-iso-countries ──registerLocale(zh, en)──> getNames(locale) ──> [{code, name}] ──> CountryCombobox
                                                          ▲
                                              navigator.language.startsWith('zh') ? 'zh' : 'en'
                                                          ▼
                                                  cmdk <Command> search + keyboard nav + fuzzy match
```

Three new dependencies, two new code files, no backend changes.

### 3.1 New dependencies (`web/package.json`)

- `cmdk@^1.1.1` — Combobox / command-menu headless primitive (~5 kB gzip).
- `i18n-iso-countries@^7.14.0` — Pure-data package providing ISO 3166-1 alpha-2 code↔localised name maps.

### 3.2 Data migration

`config/accounts.yaml` has 3 entries; 2 use `country: UK` and 1 uses `country: CN`. The two `UK` values are rewritten to `GB` in the same commit as the component work. No alembic migration is introduced (no DB seed references country codes). Accounts created after the change default to `GB` (AddAccountWizard Step 2 default).

## 4. Component:

**Path:** `web/src/components/ui/country-combobox.tsx`

**Interface:**

```ts
interface CountryComboboxProps {
  value: string;                      // ISO 3166-1 alpha-2 (e.g. "GB", "CN")
  onValueChange: (code: string) => void;
  placeholder?: string;
  className?: string;
}
```

**Behaviour:**

1. **Locale detection** runs once per module load:

   ```ts
   const LOCALE = navigator.language.startsWith('zh') ? 'zh' : 'en';
   ```

2. **Locale registration** runs once at module top-level (idempotent on i18n-iso-countries's internal registry):

   ```ts
   import countries from 'i18n-iso-countries';
   import enLocale from 'i18n-iso-countries/langs/en.json';
   import zhLocale from 'i18n-iso-countries/langs/zh.json';
   countries.registerLocale(enLocale);
   countries.registerLocale(zhLocale);
   ```

   `en` is registered unconditionally (i18n-iso-countries ships `en` registered by default; re-registration is harmless). `zh` is registered conditionally on the same language test that detects the locale. Both imports are static-declared so the bundler includes them — total bundle size impact ≤ ~3 kB gzip combined for the two language JSON files.

3. **Name lookup** via `countries.getNames(LOCALE, { select: 'official' })` — returns `{GB: 'United Kingdom', CN: 'China', …}` (or `{GB: '英国', CN: '中国', …}).

4. **cmdk structure**:

   ```tsx
   <Popover open={open} onOpenChange={setOpen}>
     <PopoverTrigger asChild>
       <Button variant="outline" role="combobox" aria-expanded={open} className={className}>
         {value ? countryName(value) : (placeholder ?? 'Select country…')}
         <ChevronDown className="opacity-50" />
       </Button>
     </PopoverTrigger>
     <PopoverContent className="w-[--radix-popover-trigger-width] p-0" align="start">
       <Command>
         <CommandInput placeholder={LOCALE === 'zh' ? '搜索国家…' : 'Search country…'} />
         <CommandList>
           <CommandEmpty>{LOCALE === 'zh' ? '未找到国家。' : 'No country found.'}</CommandEmpty>
           {countries.map((c) => (
             <CommandItem
               key={c.code}
               value={`${c.name} ${c.code}`}        // value lets user type either code or name
               onSelect={() => {
                 onValueChange(c.code);
                 setOpen(false);
                 setQuery('');
               }}
             >
               {c.name} <span className="text-muted-foreground text-xs">{c.code}</span>
               {value === c.code && <Check className="ml-auto" />}
             </CommandItem>
           ))}
         </CommandList>
       </Command>
     </PopoverContent>
   </Popover>
   ```

   Notes:
   - `Popover` / `PopoverContent` / `PopoverTrigger` do not exist in the current `web/src/components/ui/`. The component uses Radix Popover (`@radix-ui/react-popover`) — a new dep OR a new built-on-Radix wrapper file (`web/src/components/ui/popover.tsx`). Decision: introduce `@radix-ui/react-popover` and the small wrapper file, following the existing pattern of `web/src/components/ui/{dialog,select,...}.tsx` which themselves are thin Radix wrappers. Adds ~7 kB gzip.
   - `ChevronDown` and `Check` from `lucide-react` (already a dep).
   - `Command*` come from `cmdk` directly; we style via Tailwind classes consistent with `Select` styling in `select.tsx`.
   - On `onSelect` calls `onValueChange(c.code)` and closes. Local `open` state is internal to `CountryCombobox`.
   - Filter is cmdk's built-in fuzzy match on the `value={name + code}` — user can type either "中国" or "CN".

5. **Build behaviour:** uses Vite/Tailwind. cmdk ships ESM; client-side import works with the existing Vite setup. i18n-iso-countries ships CommonJS with ESM-friendly subpaths `i18n-iso-countries/langs/<code>.json`; verified compatible with Vite. If any path resolution issue arises during implementation, fallback to `import('i18n-iso-countries/langs/zh.json', { with: { type: 'json' } })` or copy the two JSON files to `web/src/data/countries/{en,zh}.json` and import those — no plan change required, implementation choice only.

## 5. Call Sites

### 5.1 `web/src/components/assets/AddAccountWizard.tsx`

- **Delete** lines 54–60 (the `const countries = [...]` array).
- **Delete** lines 151–165 (the `<Label>Country</Label>` + `<div className="flex flex-wrap gap-2">` + `countries.map`).
- **Replace** them with:

  ```tsx
  <div className="space-y-2">
    <Label>Country</Label>
    <CountryCombobox
      value={accountData.country}
      onValueChange={(v) => setAccountData({ ...accountData, country: v })}
    />
  </div>
  ```

- **Edit** line 72: default `country: 'UK'` → `country: 'GB'`.

### 5.2 `web/src/components/assets/EditAccountDialog.tsx`

- **Delete** lines 84–91 (the `<Select value={country} onValueChange={setCountry}>` + its `<SelectContent>` and 5 `<SelectItem>`s).
- **Replace** with:

  ```tsx
  <CountryCombobox
    value={country}
    onValueChange={setCountry}
    placeholder="Select country"
  />
  ```

- Add `import { CountryCombobox } from '../ui/country-combobox';` at the top (drop the now-unused `Select`/`SelectContent`/`SelectItem` imports IF they aren't used elsewhere in the file — verify before deleting).

### 5.3 `web/src/components/settings/SettingsForm.tsx`

- **Delete** the "Supported Currencies" section as a whole: the `<div className="space-y-2 pt-2">` block containing:
  - `<Label>Supported Currencies</Label>`
  - the `flex flex-wrap gap-2` chip group with base chip `disabled` + remove ✕
  - the `flex gap-2 pt-1` Add input + Add button group
  - the `<p className="text-xs text-muted-foreground">` hint
- **Delete** line 27: `const [newCurrencyInput, setNewCurrencyInput] = useState('');`
- **Keep** the base-currency `<CurrencySelect currencies={formData.supported_currencies} ...>` as-is.
- **Keep** `Settings.supported_currencies: string[]` in `web/src/hooks/useSettings.ts` and `web/src/lib/api.ts` (unused from this UI now but the backend field remains; UI freezes it, data still flows for the currency selector options).

## 6. Data Migration

`config/accounts.yaml`:

- `accounts.acct_barclays.country: UK` → `accounts.acct_barclays.country: GB`
- `accounts.acct_xxx.country: UK` (line 22) → `accounts.acct_xxx.country: GB`
- `accounts.acct_xxx.country: CN` stays.

The change is a one-line find/replace; no migration script needed. Committed in the same commit as the UI work (single atomic change covering UK→GB across wizard default, dialog, and seed file).

## 7. Files Changed

| File | Change |
|---|---|
| `web/package.json` | + `cmdk@^1.1.1`, `i18n-iso-countries@^7.14.0`, `@radix-ui/react-popover@^1` |
| `web/src/components/ui/popover.tsx` | NEW — thin Radix Popover wrapper (matches pattern of existing ui primitives) |
| `web/src/components/ui/country-combobox.tsx` | NEW — combobox component (cmdk + i18n-iso-countries + locale detection) |
| `web/src/components/assets/AddAccountWizard.tsx` | drop local countries array + chip JSX; insert `<CountryCombobox>`; default `'GB'` |
| `web/src/components/assets/EditAccountDialog.tsx` | drop local Select+items; insert `<CountryCombobox>`; prune imports |
| `web/src/components/settings/SettingsForm.tsx` | remove Supported Currencies section + `newCurrencyInput` state |
| `config/accounts.yaml` | `UK` → `GB` (2 entries) |

## 8. Testing

- Backend: no changes, no new tests.
- Frontend gates: `npm run build` green, `npm run lint` 0 warnings.
- Manual smoke (post-build): `docker compose up -d --build`; on `/accounts/new` and Edit Account dialogs:
  - Type "中" → suggestion list shows 中国 (and other countries containing the character, e.g. 中国台湾).
  - Type "CN" → suggestion list shows 中国 (input fuzzy-matches code).
  - Open in `en-US` browser → label "China" / "United Kingdom".
  - Selected value shown on trigger button matches chosen locale's name.
- On `/settings` page: the "Supported Currencies" section is gone; base currency selector still works; pushing Save does not error (`supported_currencies` still flows through `formData` unchanged).

## 9. Error Handling

| Case | Behaviour |
|---|---|
| `navigator.language` not set / unusual | Falls back to `'en'` via `startsWith('zh')` check |
| `value` prop is an unknown code (e.g. legacy `'UK'` slipped through migration) | Button renders the raw code (`'UK'`) — graceful degradation; no error throw |
| Country list query returns empty | `CommandEmpty` shows the localised "No country found" string |
| User types non-matching text | cmdk handles; no custom error state |

## 10. Limitations / Future Work

- **Locale explicit override**: a per-user language preference could supersede `navigator.language`; tracked as a future task.
- **Currency selector on cmdk**: if `supported_currencies` grows past ~50, retrofitting `CurrencySelect` to use `cmdk` is the obvious next step; out of scope here.
- **Other ISO codes** (alpha-3) not offered; alpha-2 is the canonical form for accounts.
- **SettingsForm editor reactivation**: when the product decision changes to allow user editing of `supported_currencies` again, the deleted section can be restored from git history (commit prior to this feature).
- **i18n beyond country names**: this change localises only country names, not the rest of the UI; a full i18n framework is out of scope.