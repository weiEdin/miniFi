# i18n Preferred Language Design

**Date**: 2026-07-23
**Status**: Approved
**Scope**: Full UI translation (en/zh) with backend-persisted language preference

## Problem

The miniFi frontend has ~300 hardcoded English UI strings across 34 files. Users need the ability to switch the interface to Chinese. The `CountryCombobox` currently detects language from `navigator.language`, which is inconsistent with a user-controlled setting.

## Goals

1. Default system language to English
2. Add a `preferred_language` setting (en/zh) stored in `settings.yaml`
3. Full UI translation of all page headings, labels, buttons, dialogs, error messages, etc.
4. CountryCombobox language driven by the setting, not `navigator.language`

## Approach

**react-i18next** with **namespace-based** translation files.

## Backend Changes

### `src/core/schemas.py`

Add `preferred_language` field to `SettingsConfig`:

```python
preferred_language: str = Field(default="en", pattern=r"^(en|zh)$")
```

### `config/settings.yaml`

Add:
```yaml
preferred_language: en
```

### API

No changes needed. `GET /api/settings` returns the field, `PUT /api/settings` accepts it via existing `SettingsConfig` schema.

## Frontend i18n Setup

### Dependencies

```bash
npm install react-i18next i18next
```

### Configuration (`web/src/i18n/index.ts`)

- Initialize i18next with `en` as default language
- Load translation resources from JSON namespace files
- Fallback language: `en`

### App Initialization (`web/src/main.tsx`)

1. App mounts
2. Fetch settings via `GET /api/settings`
3. Call `i18n.changeLanguage(settings.preferred_language)`
4. Render UI

### CountryCombobox

Remove its own `LOCALE` constant and `UI_STRINGS`. Use:
- `i18n.language` for country name locale (via `i18n-iso-countries`)
- `t('common:searchCountry')` / `t('common:noCountryFound')` for UI strings

## Translation File Structure

**10 namespaces** organized by page:

| Namespace | Scope |
|-----------|-------|
| `common` | Cancel, Save, Delete, Edit, Back, Active, Inactive, optional, Name, Type, Value, Currency, etc. |
| `dashboard` | Dashboard page headings, card titles, chart labels |
| `assets` | Assets page |
| `liabilities` | Liabilities page |
| `accounts` | Accounts list, AccountDetail, PositionDetail, AddAccountWizard, EditAccountDialog, AssetAccounts, LiabilityAccounts |
| `settings` | Settings page + SettingsForm |
| `rules` | Rules page + RuleTypeList/Form + RuleInstanceList/Form |
| `reports` | Reports page + ReportList |
| `sync` | Synchronizers page |
| `import` | ImportPreview, ManualEntry, FileUpload, ImportHistory |

### File Layout

```
web/src/i18n/
  index.ts              # i18next configuration
  en/
    common.json
    dashboard.json
    assets.json
    liabilities.json
    accounts.json
    settings.json
    rules.json
    reports.json
    sync.json
    import.json
  zh/
    common.json
    dashboard.json
    assets.json
    liabilities.json
    accounts.json
    settings.json
    rules.json
    reports.json
    sync.json
    import.json
```

### Key Structure Examples

**en/common.json**:
```json
{
  "cancel": "Cancel",
  "save": "Save",
  "delete": "Delete",
  "edit": "Edit",
  "back": "← Back",
  "active": "Active",
  "inactive": "Inactive",
  "optional": "optional",
  "name": "Name",
  "type": "Type",
  "value": "Value",
  "currency": "Currency"
}
```

**zh/common.json**:
```json
{
  "cancel": "取消",
  "save": "保存",
  "delete": "删除",
  "edit": "编辑",
  "back": "← 返回",
  "active": "活跃",
  "inactive": "停用",
  "optional": "可选",
  "name": "名称",
  "type": "类型",
  "value": "价值",
  "currency": "货币"
}
```

### Pluralization

Use i18next built-in plural forms:
```json
{ "position_one": "{{count}} position", "position_other": "{{count}} positions" }
```

### Interpolation

Use `{{variable}}` for dynamic values:
```json
{ "syncedRates": "Synced {{count}} rates" }
```

## Component Migration Pattern

Each component gets a `useTranslation()` call and string replacements:

Before:
```tsx
<h1>Dashboard</h1>
<Button>Cancel</Button>
```

After:
```tsx
const { t } = useTranslation('dashboard');
<h1>{t('title')}</h1>
<Button>{t('common:cancel')}</Button>
```

**Component-level scoping**: Each component imports only the namespaces it needs. Cross-namespace references use `namespace:key` syntax.

**~300 strings** across **34 files** will be migrated.

## Settings UI

Add a "Language" section to `SettingsForm.tsx`:
- `<Select>` dropdown with two options: "English" / "中文"
- Saves `preferred_language` to `settings.yaml` via `PUT /api/settings`
- On save, calls `i18n.changeLanguage(newLanguage)` to immediately update the UI

## Error Handling

- Invalid `preferred_language` values rejected by Pydantic validator (pattern `^(en|zh)$`)
- i18next falls back to `en` if translation key missing
- CountryCombobox falls back to language code if country name unavailable

## Testing

- `npm run build` must pass
- `npm run lint` must pass (0 warnings)
- Manual verification: toggle language in Settings, confirm all pages update
- Backend tests: verify `preferred_language` field round-trips through API
