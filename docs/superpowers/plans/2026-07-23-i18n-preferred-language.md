# i18n Preferred Language Implementation Plan

> **For agentic workers:** REQUIRED SUB-SKILL: Use superpowers:subagent-driven-development (recommended) or superpowers:executing-plans to implement this plan task-by-task. Steps use checkbox (`- [ ]`) syntax for tracking.

**Goal:** Add full English/Chinese UI translation with a backend-persisted language preference setting.

**Architecture:** react-i18next with 10 namespace-based translation files. Language preference stored in `settings.yaml` via `preferred_language` field. App fetches language on init and applies it. Settings page allows toggling.

**Tech Stack:** react-i18next, i18next, Pydantic v2, FastAPI, YAML

## Global Constraints

- Default language: `en`
- Supported languages: `en`, `zh`
- `preferred_language` field pattern: `^(en|zh)$`
- 10 translation namespaces: common, dashboard, assets, liabilities, accounts, settings, rules, reports, sync, import
- All ~300 strings across 34 files must be migrated
- `npm run build` and `npm run lint` must pass after each task
- Backend pre-existing test failures (3 tests) are out of scope

---

## File Structure

### New files

| File | Purpose |
|------|---------|
| `web/src/i18n/index.ts` | i18next configuration and initialization |
| `web/src/i18n/en/common.json` | English common translations |
| `web/src/i18n/en/dashboard.json` | English dashboard translations |
| `web/src/i18n/en/assets.json` | English assets translations |
| `web/src/i18n/en/liabilities.json` | English liabilities translations |
| `web/src/i18n/en/accounts.json` | English accounts translations |
| `web/src/i18n/en/settings.json` | English settings translations |
| `web/src/i18n/en/rules.json` | English rules translations |
| `web/src/i18n/en/reports.json` | English reports translations |
| `web/src/i18n/en/sync.json` | English sync translations |
| `web/src/i18n/en/import.json` | English import translations |
| `web/src/i18n/zh/common.json` | Chinese common translations |
| `web/src/i18n/zh/dashboard.json` | Chinese dashboard translations |
| `web/src/i18n/zh/assets.json` | Chinese assets translations |
| `web/src/i18n/zh/liabilities.json` | Chinese liabilities translations |
| `web/src/i18n/zh/accounts.json` | Chinese accounts translations |
| `web/src/i18n/zh/settings.json` | Chinese settings translations |
| `web/src/i18n/zh/rules.json` | Chinese rules translations |
| `web/src/i18n/zh/reports.json` | Chinese reports translations |
| `web/src/i18n/zh/sync.json` | Chinese sync translations |
| `web/src/i18n/zh/import.json` | Chinese import translations |

### Modified files

| File | Change |
|------|--------|
| `src/core/schemas.py` | Add `preferred_language` field to `SettingsConfig` |
| `config/settings.yaml` | Add `preferred_language: en` |
| `web/src/main.tsx` | Import i18n, fetch settings, set language |
| `web/src/components/layout/Header.tsx` | Replace nav labels with `t()` calls |
| `web/src/pages/Dashboard.tsx` | Replace all strings with `t()` calls |
| `web/src/pages/Assets.tsx` | Replace strings with `t()` calls |
| `web/src/pages/Liabilities.tsx` | Replace strings with `t()` calls |
| `web/src/pages/Accounts.tsx` | Replace strings with `t()` calls |
| `web/src/pages/AccountDetail.tsx` | Replace strings with `t()` calls |
| `web/src/pages/PositionDetail.tsx` | Replace strings with `t()` calls |
| `web/src/pages/AssetAccounts.tsx` | Replace strings with `t()` calls |
| `web/src/pages/LiabilityAccounts.tsx` | Replace strings with `t()` calls |
| `web/src/pages/Rules.tsx` | Replace strings with `t()` calls |
| `web/src/pages/Reports.tsx` | Replace strings with `t()` calls |
| `web/src/pages/Synchronizers.tsx` | Replace strings with `t()` calls |
| `web/src/pages/Settings.tsx` | Replace strings with `t()` calls |
| `web/src/components/settings/SettingsForm.tsx` | Replace strings + add language selector |
| `web/src/components/assets/AddAccountWizard.tsx` | Replace strings with `t()` calls |
| `web/src/components/assets/EditAccountDialog.tsx` | Replace strings with `t()` calls |
| `web/src/components/accounts/AccountCardGrid.tsx` | Replace strings with `t()` calls |
| `web/src/components/accounts/AccountTypeTabs.tsx` | Replace strings with `t()` calls |
| `web/src/components/dashboard/HealthScoreCard.tsx` | Replace strings with `t()` calls |
| `web/src/components/dashboard/HealthGrid.tsx` | Replace strings with `t()` calls |
| `web/src/components/dashboard/ActionItems.tsx` | Replace strings with `t()` calls |
| `web/src/components/dashboard/PieChartContent.tsx` | Replace strings with `t()` calls |
| `web/src/components/dashboard/AssetPieChart.tsx` | Replace strings with `t()` calls |
| `web/src/components/rules/RuleTypeList.tsx` | Replace strings with `t()` calls |
| `web/src/components/rules/RuleTypeForm.tsx` | Replace strings with `t()` calls |
| `web/src/components/rules/RuleInstanceList.tsx` | Replace strings with `t()` calls |
| `web/src/components/rules/RuleInstanceForm.tsx` | Replace strings with `t()` calls |
| `web/src/components/reports/ReportList.tsx` | Replace strings with `t()` calls |
| `web/src/components/import/ImportPreview.tsx` | Replace strings with `t()` calls |
| `web/src/components/import/ManualEntry.tsx` | Replace strings with `t()` calls |
| `web/src/components/import/FileUpload.tsx` | Replace strings with `t()` calls |
| `web/src/components/import/ImportHistory.tsx` | Replace strings with `t()` calls |
| `web/src/components/ui/country-combobox.tsx` | Use i18n instead of navigator.language |
| `web/src/hooks/useSettings.ts` | Add `preferred_language` to Settings interface |

---

### Task 1: Backend — Add preferred_language to SettingsConfig

**Files:**
- Modify: `src/core/schemas.py:144-181`
- Modify: `config/settings.yaml`

**Interfaces:**
- Consumes: existing `SettingsConfig` model
- Produces: `SettingsConfig.preferred_language` field (str, default "en", pattern `^(en|zh)$`)

- [ ] **Step 1: Add preferred_language field to SettingsConfig**

In `src/core/schemas.py`, add the field to `SettingsConfig`:

```python
class SettingsConfig(BaseModel):
    base_currency: str = Field(default="CNY", pattern=r"^[A-Z]{3}$")
    supported_currencies: list[str] = Field(
        default_factory=lambda: ["CNY", "USD", "GBP", "EUR", "JPY", "HKD"]
    )
    fx_provider: str = "frankfurter"
    preferred_language: str = Field(default="en", pattern=r"^(en|zh)$")
    health_score: HealthScoreConfig = HealthScoreConfig()
    transfer_matching: TransferMatchingConfig = TransferMatchingConfig()
```

- [ ] **Step 2: Add preferred_language to settings.yaml**

In `config/settings.yaml`, add the field after `fx_provider`:

```yaml
base_currency: CNY
fx_provider: frankfurter
preferred_language: en
health_score:
  ...
```

- [ ] **Step 3: Verify backend loads correctly**

Run: `cd /Users/wei/aiproject/opencode/miniFi && python -c "from src.core.config import load_settings_config; s = load_settings_config(); print(s.preferred_language)"`
Expected: `en`

- [ ] **Step 4: Commit**

```bash
git add src/core/schemas.py config/settings.yaml
git commit -m "feat: add preferred_language field to SettingsConfig"
```

---

### Task 2: Frontend Setup — Install deps and create i18n config

**Files:**
- Create: `web/src/i18n/index.ts`
- Modify: `web/package.json` (via npm install)

**Interfaces:**
- Consumes: npm registry
- Produces: `i18n` instance ready for use via `import '@/i18n'`

- [ ] **Step 1: Install react-i18next and i18next**

Run: `cd /Users/wei/aiproject/opencode/miniFi/web && npm install react-i18next i18next`

- [ ] **Step 2: Create i18n configuration**

Create `web/src/i18n/index.ts`:

```typescript
import i18n from 'i18next';
import { initReactI18next } from 'react-i18next';

import commonEn from './en/common.json';
import dashboardEn from './en/dashboard.json';
import assetsEn from './en/assets.json';
import liabilitiesEn from './en/liabilities.json';
import accountsEn from './en/accounts.json';
import settingsEn from './en/settings.json';
import rulesEn from './en/rules.json';
import reportsEn from './en/reports.json';
import syncEn from './en/sync.json';
import importEn from './en/import.json';

import commonZh from './zh/common.json';
import dashboardZh from './zh/dashboard.json';
import assetsZh from './zh/assets.json';
import liabilitiesZh from './zh/liabilities.json';
import accountsZh from './zh/accounts.json';
import settingsZh from './zh/settings.json';
import rulesZh from './zh/rules.json';
import reportsZh from './zh/reports.json';
import syncZh from './zh/sync.json';
import importZh from './zh/import.json';

i18n.use(initReactI18next).init({
  resources: {
    en: {
      common: commonEn,
      dashboard: dashboardEn,
      assets: assetsEn,
      liabilities: liabilitiesEn,
      accounts: accountsEn,
      settings: settingsEn,
      rules: rulesEn,
      reports: reportsEn,
      sync: syncEn,
      import: importEn,
    },
    zh: {
      common: commonZh,
      dashboard: dashboardZh,
      assets: assetsZh,
      liabilities: liabilitiesZh,
      accounts: accountsZh,
      settings: settingsZh,
      rules: rulesZh,
      reports: reportsZh,
      sync: syncZh,
      import: importZh,
    },
  },
  lng: 'en',
  fallbackLng: 'en',
  ns: ['common', 'dashboard', 'assets', 'liabilities', 'accounts', 'settings', 'rules', 'reports', 'sync', 'import'],
  defaultNS: 'common',
  interpolation: {
    escapeValue: false,
  },
});

export default i18n;
```

- [ ] **Step 3: Verify build passes**

Run: `cd /Users/wei/aiproject/opencode/miniFi/web && npm run build 2>&1 | tail -5`
Expected: build succeeds (translation files don't exist yet, but TypeScript won't error on JSON imports)

- [ ] **Step 4: Commit**

```bash
git add web/package.json web/package-lock.json web/src/i18n/index.ts
git commit -m "feat: install react-i18next and create i18n config"
```

---

### Task 3: Create English Translation Files

**Files:**
- Create: `web/src/i18n/en/common.json`
- Create: `web/src/i18n/en/dashboard.json`
- Create: `web/src/i18n/en/assets.json`
- Create: `web/src/i18n/en/liabilities.json`
- Create: `web/src/i18n/en/accounts.json`
- Create: `web/src/i18n/en/settings.json`
- Create: `web/src/i18n/en/rules.json`
- Create: `web/src/i18n/en/reports.json`
- Create: `web/src/i18n/en/sync.json`
- Create: `web/src/i18n/en/import.json`

**Interfaces:**
- Consumes: string inventory from spec
- Produces: 10 JSON files with all English translation keys

- [ ] **Step 1: Create en/common.json**

Create `web/src/i18n/en/common.json`:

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
  "currency": "Currency",
  "account": "Account",
  "asset": "Asset",
  "liability": "Liability",
  "memo": "Memo",
  "date": "Date",
  "status": "Status",
  "accountType": "Account Type",
  "accountName": "Account Name",
  "institution": "Institution",
  "accountNumber": "Account Number",
  "sortCode": "Sort Code",
  "assetType": "Asset Type",
  "liabilityType": "Liability Type",
  "interestRate": "Interest Rate",
  "interestRatePercent": "Interest Rate (%)",
  "creditCard": "Credit Card",
  "mortgage": "Mortgage",
  "loan": "Loan",
  "cash": "Cash",
  "equity": "Equity",
  "fixedIncome": "Fixed Income",
  "realEstate": "Real Estate",
  "pension": "Pension",
  "commodity": "Commodity",
  "alternative": "Alternative",
  "position": "position",
  "positions": "positions",
  "created": "Created:",
  "updated": "Updated:",
  "deleted": "Deleted:",
  "confirmSync": "Confirm Sync",
  "syncNow": "Sync Now",
  "syncing": "Syncing...",
  "selectType": "Select type",
  "never": "Never",
  "na": "N/A",
  "unknownAccount": "Unknown Account",
  "no": "No",
  "areYouSureDelete": "Are you sure you want to delete",
  "saveChanges": "Save Changes",
  "selectCountry": "Select country",
  "selectCurrency": "Select currency",
  "searchCountry": "Search country…",
  "noCountryFound": "No country found."
}
```

- [ ] **Step 2: Create en/dashboard.json**

Create `web/src/i18n/en/dashboard.json`:

```json
{
  "title": "Dashboard",
  "netWorth": "Net Worth",
  "totalAssetValue": "Total Asset Value",
  "totalLiability": "Total Liability",
  "byType": "By Type",
  "byCurrency": "By Currency",
  "accounts": "Accounts",
  "assets": "Assets",
  "clickToManage": "Click to manage",
  "actionItems": "Action Items",
  "noPendingActions": "No pending actions",
  "healthScore": "Health Score",
  "errorLoading": "Error loading dashboard",
  "noData": "No data",
  "assetsLabel": "Assets",
  "liabilitiesLabel": "Liabilities",
  "liquidity": "Liquidity",
  "cashflow": "Cashflow",
  "debt": "Debt",
  "concentration": "Concentration",
  "freshness": "Freshness",
  "action": "Action",
  "needsAttention": "needs attention",
  "assetDistribution": "Asset Distribution"
}
```

- [ ] **Step 3: Create en/assets.json**

Create `web/src/i18n/en/assets.json`:

```json
{
  "title": "Assets",
  "nativeSum": "native sum:"
}
```

- [ ] **Step 4: Create en/liabilities.json**

Create `web/src/i18n/en/liabilities.json`:

```json
{
  "title": "Liabilities",
  "nativeSum": "native sum:"
}
```

- [ ] **Step 5: Create en/accounts.json**

Create `web/src/i18n/en/accounts.json`:

```json
{
  "title": "Accounts",
  "showInactive": "Show inactive",
  "addAccount": "+ Add Account",
  "noAccountsFound": "No accounts found",
  "noPositionsFound": "No positions found",
  "currentAccount": "Current Account",
  "savingsAccount": "Savings Account",
  "investmentAccount": "Investment Account",
  "property": "Property",
  "insurance": "Insurance",
  "all": "All",
  "current": "Current",
  "savings": "Savings",
  "investment": "Investment",
  "accountInfo": "Account Info",
  "totalValue": "Total Value",
  "editAccount": "Edit Account",
  "deactivate": "Deactivate",
  "activate": "Activate",
  "deleteAccount": "Delete Account",
  "deactivateAccount": "Deactivate Account",
  "positionsTitle": "Positions",
  "addPosition": "Add Position",
  "accountDetail": "Account Detail",
  "detail": "Detail",
  "positionInfo": "Position Info",
  "currentValue": "Current Value",
  "lastUpdated": "Last Updated",
  "editPosition": "Edit Position",
  "deletePosition": "Delete Position",
  "valueHistoryDays": "Value History (30 days)",
  "updateValue": "Update Value",
  "deleteHistoryEntry": "Delete History Entry",
  "noPositionsYet": "No positions yet. Add one to start tracking.",
  "noHistoryYet": "No history yet",
  "noDetailsProvided": "No details provided.",
  "warningDelete": "Warning: This will permanently delete:",
  "accountInformation": "Account information",
  "allPositions": "All positions",
  "warningDeactivate": "Are you sure you want to deactivate",
  "confirmSyncAccount": "Account",
  "confirmSyncUpdate": "Update",
  "confirmSyncCreate": "Create",
  "confirmSyncDate": "Date:",
  "confirmSyncWillCreate": "Will Create",
  "confirmSyncWillUpdate": "Will Update",
  "confirmSyncWillDelete": "Will Delete",
  "syncResult": "Sync Result",
  "accountDetailPlaceholder": "Additional notes about this account...",
  "positionName": "Position Name",
  "optionallyAddFirstPosition": "Optionally add your first position to this account.",
  "notesAboutPosition": "Notes about this position...",
  "enterMemo": "Enter memo...",
  "viewMemo": "View memo",
  "deleteEntry": "Delete entry",
  "areYouSureDeleteEntryFor": "Are you sure you want to delete the entry for",
  "areYouSureDeletePosition": "Are you sure you want to delete",
  "thisWillAlsoDeleteAllHistoryEntries": "This will also delete all history entries"
}
```

- [ ] **Step 6: Create en/settings.json**

Create `web/src/i18n/en/settings.json`:

```json
{
  "title": "Settings",
  "failedToLoad": "Failed to load settings",
  "systemConfiguration": "System Configuration",
  "exchangeRate": "Exchange Rate",
  "baseCurrency": "Base Currency",
  "provider": "Provider",
  "frankfurterProvider": "Frankfurter (ECB data)",
  "frankfurterDescription": "Exchange rates provided by European Central Bank via Frankfurter API",
  "syncToday": "Sync Today",
  "lastSynced": "Last synced:",
  "syncedRates": "Synced",
  "rates": "rates",
  "failedToSync": "Failed to sync",
  "currentRates": "Current Rates",
  "noRatesFor": "No rates for",
  "clickSyncTodayToFetch": "Click Sync Today to fetch rates.",
  "healthScoreWeights": "Health Score Weights",
  "statusThresholds": "Status Thresholds",
  "transferMatching": "Transfer Matching",
  "enableTransferMatching": "Enable Transfer Matching",
  "automaticallyMatchTransfers": "Automatically match transfers between accounts",
  "enabled": "Enabled",
  "disabled": "Disabled",
  "saving": "Saving...",
  "language": "Language",
  "english": "English",
  "chinese": "中文"
}
```

- [ ] **Step 7: Create en/rules.json**

Create `web/src/i18n/en/rules.json`:

```json
{
  "title": "Rules Management",
  "ruleTypes": "Rule Types",
  "addRuleType": "+ Add Rule Type",
  "editRuleType": "Edit Rule Type",
  "ruleInstances": "Rule Instances",
  "addInstance": "+ Add Instance",
  "editRuleInstance": "Edit Rule Instance",
  "addRuleInstance": "Add Rule Instance",
  "ruleIdPlaceholder": "Rule ID (e.g. balance_below)",
  "ruleTypeLabel": "Rule Type",
  "threshold": "Threshold",
  "staleness": "Staleness",
  "ratio": "Ratio",
  "unitLabel": "Unit",
  "percent": "Percent",
  "days": "Days",
  "months": "Months",
  "defaultValue": "Default Value",
  "scopeLabel": "Scope",
  "global": "Global",
  "descriptionLabel": "Description",
  "relatedAnalyzer": "Related Analyzer",
  "relatedAnalyzerPlaceholder": "Related Analyzer (e.g. liquidity)",
  "default": "Default",
  "valueLabel": "Value"
}
```

- [ ] **Step 8: Create en/reports.json**

Create `web/src/i18n/en/reports.json`:

```json
{
  "title": "Reports",
  "lastGenerated": "Last generated:",
  "view": "View",
  "generate": "Generate",
  "exportPdf": "Export PDF"
}
```

- [ ] **Step 9: Create en/sync.json**

Create `web/src/i18n/en/sync.json`:

```json
{
  "title": "Synchronizers",
  "addSynchronizer": "Add Synchronizer",
  "editSynchronizer": "Edit Synchronizer",
  "deleteSynchronizer": "Delete Synchronizer",
  "noSynchronizersConfigured": "No synchronizers configured. Click \"Add Synchronizer\" to get started.",
  "providerLabel": "Provider:",
  "queryIdLabel": "Query ID:",
  "accountLabel": "Account:",
  "notLinked": "Not linked",
  "accountNameLabel": "Account Name:",
  "lastSyncLabel": "Last Sync:",
  "history": "History",
  "syncResult": "Sync Result",
  "createdLabel": "Created:",
  "updatedLabel": "Updated:",
  "deletedLabel": "Deleted:",
  "tokenLabel": "Token",
  "flexWebServiceToken": "Flex Web Service Token",
  "flexQueryId": "Flex Query ID",
  "apiUrl": "API URL",
  "interactiveBrokers": "Interactive Brokers",
  "confirmSyncTitle": "Confirm Sync",
  "confirmSyncAccount": "Account",
  "confirmSyncUpdate": "Update",
  "confirmSyncCreate": "Create",
  "confirmSyncDate": "Date:",
  "confirmSyncWillCreate": "Will Create",
  "confirmSyncWillUpdate": "Will Update",
  "confirmSyncWillDelete": "Will Delete",
  "syncHistory": "Sync History",
  "noSyncHistoryYet": "No sync history yet.",
  "positionsLabel": "Positions:",
  "areYouSureDeleteSynchronizer": "Are you sure you want to delete this synchronizer? This will also delete all sync history."
}
```

- [ ] **Step 10: Create en/import.json**

Create `web/src/i18n/en/import.json`:

```json
{
  "importPreview": "Import Preview",
  "records": "records",
  "dateColumn": "Date",
  "descriptionColumn": "Description",
  "amountColumn": "Amount",
  "categoryColumn": "Category",
  "moreRows": "... and {{count}} more rows",
  "confirmImport": "Confirm Import",
  "manualEntry": "Manual Entry",
  "assetTypeLabel": "Asset Type",
  "assetName": "Asset Name",
  "valueLabel": "Value",
  "currencyLabel": "Currency",
  "saveEntry": "Save Entry",
  "dragDropCsvPdf": "Drag & Drop CSV/PDF here",
  "or": "or",
  "browseFiles": "Browse Files",
  "importHistory": "Import History",
  "noImportHistory": "No import history",
  "success": "success",
  "failed": "failed"
}
```

- [ ] **Step 11: Verify build passes**

Run: `cd /Users/wei/aiproject/opencode/miniFi/web && npm run build 2>&1 | tail -5`
Expected: build succeeds

- [ ] **Step 12: Commit**

```bash
git add web/src/i18n/en/
git commit -m "feat: add English translation files for all namespaces"
```

---

### Task 4: Create Chinese Translation Files

**Files:**
- Create: `web/src/i18n/zh/common.json`
- Create: `web/src/i18n/zh/dashboard.json`
- Create: `web/src/i18n/zh/assets.json`
- Create: `web/src/i18n/zh/liabilities.json`
- Create: `web/src/i18n/zh/accounts.json`
- Create: `web/src/i18n/zh/settings.json`
- Create: `web/src/i18n/zh/rules.json`
- Create: `web/src/i18n/zh/reports.json`
- Create: `web/src/i18n/zh/sync.json`
- Create: `web/src/i18n/zh/import.json`

**Interfaces:**
- Consumes: English translation keys from Task 3
- Produces: 10 JSON files with all Chinese translation keys

- [ ] **Step 1: Create zh/common.json**

Create `web/src/i18n/zh/common.json`:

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
  "currency": "货币",
  "account": "账户",
  "asset": "资产",
  "liability": "负债",
  "memo": "备注",
  "date": "日期",
  "status": "状态",
  "accountType": "账户类型",
  "accountName": "账户名称",
  "institution": "机构",
  "accountNumber": "账号",
  "sortCode": "排序码",
  "assetType": "资产类型",
  "liabilityType": "负债类型",
  "interestRate": "利率",
  "interestRatePercent": "利率 (%)",
  "creditCard": "信用卡",
  "mortgage": "抵押贷款",
  "loan": "贷款",
  "cash": "现金",
  "equity": "股票",
  "fixedIncome": "固定收益",
  "realEstate": "房地产",
  "pension": "养老金",
  "commodity": "商品",
  "alternative": "另类投资",
  "position": "持仓",
  "positions": "持仓",
  "created": "已创建:",
  "updated": "已更新:",
  "deleted": "已删除:",
  "confirmSync": "确认同步",
  "syncNow": "立即同步",
  "syncing": "同步中...",
  "selectType": "选择类型",
  "never": "从未",
  "na": "无",
  "unknownAccount": "未知账户",
  "no": "无",
  "areYouSureDelete": "确定要删除吗",
  "saveChanges": "保存更改",
  "selectCountry": "选择国家",
  "selectCurrency": "选择货币",
  "searchCountry": "搜索国家…",
  "noCountryFound": "未找到国家。"
}
```

- [ ] **Step 2: Create zh/dashboard.json**

Create `web/src/i18n/zh/dashboard.json`:

```json
{
  "title": "仪表盘",
  "netWorth": "净资产",
  "totalAssetValue": "总资产",
  "totalLiability": "总负债",
  "byType": "按类型",
  "byCurrency": "按货币",
  "accounts": "账户",
  "assets": "资产",
  "clickToManage": "点击管理",
  "actionItems": "待办事项",
  "noPendingActions": "无待办事项",
  "healthScore": "健康评分",
  "errorLoading": "加载仪表盘失败",
  "noData": "无数据",
  "assetsLabel": "资产",
  "liabilitiesLabel": "负债",
  "liquidity": "流动性",
  "cashflow": "现金流",
  "debt": "债务",
  "concentration": "集中度",
  "freshness": "新鲜度",
  "action": "行动",
  "needsAttention": "需要关注",
  "assetDistribution": "资产分布"
}
```

- [ ] **Step 3: Create zh/assets.json**

Create `web/src/i18n/zh/assets.json`:

```json
{
  "title": "资产",
  "nativeSum": "原币合计:"
}
```

- [ ] **Step 4: Create zh/liabilities.json**

Create `web/src/i18n/zh/liabilities.json`:

```json
{
  "title": "负债",
  "nativeSum": "原币合计:"
}
```

- [ ] **Step 5: Create zh/accounts.json**

Create `web/src/i18n/zh/accounts.json`:

```json
{
  "title": "账户",
  "showInactive": "显示停用账户",
  "addAccount": "+ 添加账户",
  "noAccountsFound": "未找到账户",
  "noPositionsFound": "未找到持仓",
  "currentAccount": "活期账户",
  "savingsAccount": "储蓄账户",
  "investmentAccount": "投资账户",
  "property": "房产",
  "insurance": "保险",
  "all": "全部",
  "current": "活期",
  "savings": "储蓄",
  "investment": "投资",
  "accountInfo": "账户信息",
  "totalValue": "总价值",
  "editAccount": "编辑账户",
  "deactivate": "停用",
  "activate": "启用",
  "deleteAccount": "删除账户",
  "deactivateAccount": "停用账户",
  "positionsTitle": "持仓",
  "addPosition": "添加持仓",
  "accountDetail": "账户详情",
  "detail": "详情",
  "positionInfo": "持仓信息",
  "currentValue": "当前价值",
  "lastUpdated": "最后更新",
  "editPosition": "编辑持仓",
  "deletePosition": "删除持仓",
  "valueHistoryDays": "价值历史 (30天)",
  "updateValue": "更新价值",
  "deleteHistoryEntry": "删除历史记录",
  "noPositionsYet": "暂无持仓。添加一个开始追踪。",
  "noHistoryYet": "暂无历史记录",
  "noDetailsProvided": "未提供详情。",
  "warningDelete": "警告: 这将永久删除:",
  "accountInformation": "账户信息",
  "allPositions": "所有持仓",
  "warningDeactivate": "确定要停用吗",
  "confirmSyncAccount": "账户",
  "confirmSyncUpdate": "更新",
  "confirmSyncCreate": "创建",
  "confirmSyncDate": "日期:",
  "confirmSyncWillCreate": "将创建",
  "confirmSyncWillUpdate": "将更新",
  "confirmSyncWillDelete": "将删除",
  "syncResult": "同步结果",
  "accountDetailPlaceholder": "关于此账户的附加说明...",
  "positionName": "持仓名称",
  "optionallyAddFirstPosition": "可选择添加第一个持仓到此账户。",
  "notesAboutPosition": "关于此持仓的说明...",
  "enterMemo": "输入备注...",
  "viewMemo": "查看备注",
  "deleteEntry": "删除记录",
  "areYouSureDeleteEntryFor": "确定要删除此记录吗",
  "areYouSureDeletePosition": "确定要删除吗",
  "thisWillAlsoDeleteAllHistoryEntries": "这将同时删除所有历史记录"
}
```

- [ ] **Step 6: Create zh/settings.json**

Create `web/src/i18n/zh/settings.json`:

```json
{
  "title": "设置",
  "failedToLoad": "加载设置失败",
  "systemConfiguration": "系统配置",
  "exchangeRate": "汇率",
  "baseCurrency": "基准货币",
  "provider": "数据源",
  "frankfurterProvider": "Frankfurter (ECB 数据)",
  "frankfurterDescription": "汇率由欧洲央行通过 Frankfurter API 提供",
  "syncToday": "今日同步",
  "lastSynced": "上次同步:",
  "syncedRates": "已同步",
  "rates": "条汇率",
  "failedToSync": "同步失败",
  "currentRates": "当前汇率",
  "noRatesFor": "暂无",
  "clickSyncTodayToFetch": "的汇率。点击今日同步获取。",
  "healthScoreWeights": "健康评分权重",
  "statusThresholds": "状态阈值",
  "transferMatching": "转账匹配",
  "enableTransferMatching": "启用转账匹配",
  "automaticallyMatchTransfers": "自动匹配账户间的转账",
  "enabled": "已启用",
  "disabled": "已停用",
  "saving": "保存中...",
  "language": "语言",
  "english": "English",
  "chinese": "中文"
}
```

- [ ] **Step 7: Create zh/rules.json**

Create `web/src/i18n/zh/rules.json`:

```json
{
  "title": "规则管理",
  "ruleTypes": "规则类型",
  "addRuleType": "+ 添加规则类型",
  "editRuleType": "编辑规则类型",
  "ruleInstances": "规则实例",
  "addInstance": "+ 添加实例",
  "editRuleInstance": "编辑规则实例",
  "addRuleInstance": "添加规则实例",
  "ruleIdPlaceholder": "规则 ID (如 balance_below)",
  "ruleTypeLabel": "规则类型",
  "threshold": "阈值",
  "staleness": "过期",
  "ratio": "比率",
  "unitLabel": "单位",
  "percent": "百分比",
  "days": "天",
  "months": "月",
  "defaultValue": "默认值",
  "scopeLabel": "范围",
  "global": "全局",
  "descriptionLabel": "描述",
  "relatedAnalyzer": "相关分析器",
  "relatedAnalyzerPlaceholder": "相关分析器 (如 liquidity)",
  "default": "默认",
  "valueLabel": "值"
}
```

- [ ] **Step 8: Create zh/reports.json**

Create `web/src/i18n/zh/reports.json`:

```json
{
  "title": "报告",
  "lastGenerated": "上次生成:",
  "view": "查看",
  "generate": "生成",
  "exportPdf": "导出 PDF"
}
```

- [ ] **Step 9: Create zh/sync.json**

Create `web/src/i18n/zh/sync.json`:

```json
{
  "title": "同步器",
  "addSynchronizer": "添加同步器",
  "editSynchronizer": "编辑同步器",
  "deleteSynchronizer": "删除同步器",
  "noSynchronizersConfigured": "未配置同步器。点击\"添加同步器\"开始。",
  "providerLabel": "数据源:",
  "queryIdLabel": "查询 ID:",
  "accountLabel": "账户:",
  "notLinked": "未关联",
  "accountNameLabel": "账户名称:",
  "lastSyncLabel": "上次同步:",
  "history": "历史",
  "syncResult": "同步结果",
  "createdLabel": "已创建:",
  "updatedLabel": "已更新:",
  "deletedLabel": "已删除:",
  "tokenLabel": "令牌",
  "flexWebServiceToken": "Flex Web Service 令牌",
  "flexQueryId": "Flex 查询 ID",
  "apiUrl": "API 地址",
  "interactiveBrokers": "盈透证券",
  "confirmSyncTitle": "确认同步",
  "confirmSyncAccount": "账户",
  "confirmSyncUpdate": "更新",
  "confirmSyncCreate": "创建",
  "confirmSyncDate": "日期:",
  "confirmSyncWillCreate": "将创建",
  "confirmSyncWillUpdate": "将更新",
  "confirmSyncWillDelete": "将删除",
  "syncHistory": "同步历史",
  "noSyncHistoryYet": "暂无同步历史。",
  "positionsLabel": "持仓:",
  "areYouSureDeleteSynchronizer": "确定要删除此同步器吗？这将同时删除所有同步历史。"
}
```

- [ ] **Step 10: Create zh/import.json**

Create `web/src/i18n/zh/import.json`:

```json
{
  "importPreview": "导入预览",
  "records": "条记录",
  "dateColumn": "日期",
  "descriptionColumn": "描述",
  "amountColumn": "金额",
  "categoryColumn": "类别",
  "moreRows": "... 还有 {{count}} 行",
  "confirmImport": "确认导入",
  "manualEntry": "手动录入",
  "assetTypeLabel": "资产类型",
  "assetName": "资产名称",
  "valueLabel": "价值",
  "currencyLabel": "货币",
  "saveEntry": "保存录入",
  "dragDropCsvPdf": "拖拽 CSV/PDF 到此处",
  "or": "或",
  "browseFiles": "浏览文件",
  "importHistory": "导入历史",
  "noImportHistory": "暂无导入历史",
  "success": "成功",
  "failed": "失败"
}
```

- [ ] **Step 11: Verify build passes**

Run: `cd /Users/wei/aiproject/opencode/miniFi/web && npm run build 2>&1 | tail -5`
Expected: build succeeds

- [ ] **Step 12: Commit**

```bash
git add web/src/i18n/zh/
git commit -m "feat: add Chinese translation files for all namespaces"
```

---

### Task 5: App Initialization — Fetch settings and set language

**Files:**
- Modify: `web/src/main.tsx`
- Modify: `web/src/hooks/useSettings.ts`

**Interfaces:**
- Consumes: `i18n` from Task 2, `Settings` type from useSettings
- Produces: language initialized from backend settings on app load

- [ ] **Step 1: Add preferred_language to Settings interface**

In `web/src/hooks/useSettings.ts`, add the field:

```typescript
export interface Settings {
  base_currency: string;
  supported_currencies: string[];
  fx_provider: string;
  preferred_language: string;
  health_score: {
    // ... existing fields
  };
  transfer_matching: {
    enabled: boolean;
    rules: any[];
  };
}
```

- [ ] **Step 2: Modify main.tsx to initialize i18n from settings**

In `web/src/main.tsx`, add i18n import and language initialization:

```typescript
import './i18n';
import { api } from './lib/api';
import type { Settings } from './hooks/useSettings';

// After app mounts, fetch settings and set language
api.settings.get().then((settings: Settings) => {
  if (settings.preferred_language) {
    import('i18next').then(({ default: i18n }) => {
      i18n.changeLanguage(settings.preferred_language);
    });
  }
});
```

Note: The exact placement depends on the current main.tsx structure. Read the file first to determine the right integration point.

- [ ] **Step 3: Verify build passes**

Run: `cd /Users/wei/aiproject/opencode/miniFi/web && npm run build 2>&1 | tail -5`
Expected: build succeeds

- [ ] **Step 4: Commit**

```bash
git add web/src/main.tsx web/src/hooks/useSettings.ts
git commit -m "feat: initialize i18n language from backend settings"
```

---

### Task 6: Migrate Header Navigation Labels

**Files:**
- Modify: `web/src/components/layout/Header.tsx`

**Interfaces:**
- Consumes: `useTranslation('common')` from react-i18next
- Produces: Header with translated nav labels

- [ ] **Step 1: Read Header.tsx to understand current structure**

Run: `cat web/src/components/layout/Header.tsx`

- [ ] **Step 2: Replace hardcoded nav labels with t() calls**

Add `useTranslation` import and replace all nav label strings. Example pattern:

```tsx
import { useTranslation } from 'react-i18next';

// In component:
const { t } = useTranslation('common');

// Replace:
// <span>Dashboard</span>
// With:
// <span>{t('dashboard')}</span>
```

Note: The nav labels (Dashboard, Assets, Liabilities, etc.) are page names. Add these to `common.json` if not already there, or use the namespace-specific keys.

- [ ] **Step 3: Verify build passes**

Run: `cd /Users/wei/aiproject/opencode/miniFi/web && npm run build 2>&1 | tail -5`
Expected: build succeeds

- [ ] **Step 4: Commit**

```bash
git add web/src/components/layout/Header.tsx
git commit -m "feat: translate Header nav labels"
```

---

### Task 7: Migrate Dashboard Page and Components

**Files:**
- Modify: `web/src/pages/Dashboard.tsx`
- Modify: `web/src/components/dashboard/HealthScoreCard.tsx`
- Modify: `web/src/components/dashboard/HealthGrid.tsx`
- Modify: `web/src/components/dashboard/ActionItems.tsx`
- Modify: `web/src/components/dashboard/PieChartContent.tsx`
- Modify: `web/src/components/dashboard/AssetPieChart.tsx`

**Interfaces:**
- Consumes: `useTranslation('dashboard')` + `useTranslation('common')`
- Produces: All dashboard strings translated

- [ ] **Step 1: Migrate Dashboard.tsx**

Replace all hardcoded strings with `t()` calls. Key strings:
- `"Dashboard"` → `t('title')`
- `"Net Worth"` → `t('netWorth')`
- `"Total Asset Value"` → `t('totalAssetValue')`
- `"Total Liability"` → `t('totalLiability')`
- `"By Type"` → `t('byType')`
- `"By Currency"` → `t('byCurrency')`
- `"Assets"` → `t('assetsLabel')`
- `"Liabilities"` → `t('liabilitiesLabel')`
- `"Accounts"` → `t('accounts')`
- `"Click to manage"` → `t('clickToManage')`
- `"Error loading dashboard"` → `t('errorLoading')`
- `"needs attention"` → `t('needsAttention')`

- [ ] **Step 2: Migrate HealthScoreCard.tsx**

Replace `"Health Score"` → `t('healthScore')`

- [ ] **Step 3: Migrate HealthGrid.tsx**

Replace dimension labels:
- `"Liquidity"` → `t('liquidity')`
- `"Cashflow"` → `t('cashflow')`
- `"Debt"` → `t('debt')`
- `"Concentration"` → `t('concentration')`
- `"Freshness"` → `t('freshness')`
- `"Action"` → `t('action')`

- [ ] **Step 4: Migrate ActionItems.tsx**

Replace:
- `"Action Items"` → `t('actionItems')`
- `"No pending actions"` → `t('noPendingActions')`

- [ ] **Step 5: Migrate PieChartContent.tsx**

Replace `"No data"` → `t('noData')`

- [ ] **Step 6: Migrate AssetPieChart.tsx**

Replace `"Asset Distribution"` → `t('assetDistribution')`

- [ ] **Step 7: Verify build passes**

Run: `cd /Users/wei/aiproject/opencode/miniFi/web && npm run build 2>&1 | tail -5`
Expected: build succeeds

- [ ] **Step 8: Commit**

```bash
git add web/src/pages/Dashboard.tsx web/src/components/dashboard/
git commit -m "feat: translate Dashboard page and components"
```

---

### Task 8: Migrate Assets and Liabilities Pages

**Files:**
- Modify: `web/src/pages/Assets.tsx`
- Modify: `web/src/pages/Liabilities.tsx`

**Interfaces:**
- Consumes: `useTranslation('assets')`, `useTranslation('liabilities')`, `useTranslation('common')`
- Produces: Both pages with translated strings

- [ ] **Step 1: Migrate Assets.tsx**

Replace:
- `"Assets"` → `t('title')`
- `"native sum:"` → `t('nativeSum')`
- Position count labels → use `t('common:position')` / `t('common:positions')`

- [ ] **Step 2: Migrate Liabilities.tsx**

Replace:
- `"Liabilities"` → `t('title')`
- `"native sum:"` → `t('nativeSum')`
- Position count labels → use `t('common:position')` / `t('common:positions')`

- [ ] **Step 3: Verify build passes**

Run: `cd /Users/wei/aiproject/opencode/miniFi/web && npm run build 2>&1 | tail -5`
Expected: build succeeds

- [ ] **Step 4: Commit**

```bash
git add web/src/pages/Assets.tsx web/src/pages/Liabilities.tsx
git commit -m "feat: translate Assets and Liabilities pages"
```

---

### Task 9: Migrate Accounts Pages and Components

**Files:**
- Modify: `web/src/pages/Accounts.tsx`
- Modify: `web/src/pages/AccountDetail.tsx`
- Modify: `web/src/pages/PositionDetail.tsx`
- Modify: `web/src/pages/AssetAccounts.tsx`
- Modify: `web/src/pages/LiabilityAccounts.tsx`
- Modify: `web/src/components/assets/AddAccountWizard.tsx`
- Modify: `web/src/components/assets/EditAccountDialog.tsx`
- Modify: `web/src/components/accounts/AccountCardGrid.tsx`
- Modify: `web/src/components/accounts/AccountTypeTabs.tsx`

**Interfaces:**
- Consumes: `useTranslation('accounts')` + `useTranslation('common')`
- Produces: All account-related strings translated

- [ ] **Step 1: Migrate Accounts.tsx**

Replace:
- `"Accounts"` → `t('title')`
- `"Show inactive"` → `t('showInactive')`
- `"+ Add Account"` → `t('addAccount')`
- `"Active"` → `t('common:active')`
- `"Inactive"` → `t('common:inactive')`

- [ ] **Step 2: Migrate AccountDetail.tsx**

Replace all ~50 strings with `t()` calls. Key mappings:
- `"← Back"` → `t('common:back')`
- `"Account Info"` → `t('accountInfo')`
- `"Sync Now"` → `t('common:syncNow')`
- `"Detail"` → `t('detail')`
- `"Account Type"` → `t('common:accountType')`
- `"Currency"` → `t('common:currency')`
- `"Institution"` → `t('common:institution')`
- `"Account Number"` → `t('common:accountNumber')`
- `"Sort Code"` → `t('common:sortCode')`
- `"Status"` → `t('common:status')`
- `"Total Value"` → `t('totalValue')`
- `"Edit Account"` → `t('editAccount')`
- `"Deactivate"` → `t('deactivate')`
- `"Activate"` → `t('activate')`
- `"Delete Account"` → `t('deleteAccount')`
- `"Positions"` → `t('positionsTitle')`
- `"Add Position"` → `t('addPosition')`
- Dialog titles, form labels, placeholders, button text, confirmation prompts

- [ ] **Step 3: Migrate PositionDetail.tsx**

Replace all ~40 strings with `t()` calls. Key mappings:
- `"← Back"` → `t('common:back')`
- `"Position Info"` → `t('positionInfo')`
- `"Current Value"` → `t('currentValue')`
- `"Type"` → `t('common:type')`
- `"Currency"` → `t('common:currency')`
- `"Interest Rate"` → `t('common:interestRate')`
- `"Last Updated"` → `t('lastUpdated')`
- `"Account"` → `t('common:account')`
- `"Memo"` → `t('common:memo')`
- `"Edit Position"` → `t('editPosition')`
- `"Delete Position"` → `t('deletePosition')`
- `"Value History (30 days)"` → `t('valueHistoryDays')`
- `"Update Value"` → `t('updateValue')`
- Dialog titles, form labels, placeholders, button text

- [ ] **Step 4: Migrate AssetAccounts.tsx**

Replace:
- `"← Back"` → `t('common:back')`
- `"Account"` → `t('common:account')`
- `"Asset"` → `t('common:asset')`
- `"No positions found"` → `t('noPositionsFound')`
- Position count labels

- [ ] **Step 5: Migrate LiabilityAccounts.tsx**

Replace:
- `"← Back"` → `t('common:back')`
- `"Account"` → `t('common:account')`
- `"Liability"` → `t('common:liability')`
- `"No positions found"` → `t('noPositionsFound')`
- Position count labels

- [ ] **Step 6: Migrate AddAccountWizard.tsx**

Replace all form labels, placeholders, button text with `t()` calls.

- [ ] **Step 7: Migrate EditAccountDialog.tsx**

Replace all form labels, placeholders, button text with `t()` calls.

- [ ] **Step 8: Migrate AccountCardGrid.tsx**

Replace:
- `"No accounts found"` → `t('noAccountsFound')`
- `"Active"` / `"Inactive"` → `t('common:active')` / `t('common:inactive')`

- [ ] **Step 9: Migrate AccountTypeTabs.tsx**

Replace tab labels:
- `"All"` → `t('all')`
- `"Current"` → `t('current')`
- `"Savings"` → `t('savings')`
- `"Investment"` → `t('investment')`
- `"Pension"` → `t('common:pension')`
- `"Mortgage"` → `t('common:mortgage')`
- `"Credit Card"` → `t('common:creditCard')`
- `"Property"` → `t('property')`
- `"Insurance"` → `t('insurance')`
- `"Commodity"` → `t('common:commodity')`

- [ ] **Step 10: Verify build passes**

Run: `cd /Users/wei/aiproject/opencode/miniFi/web && npm run build 2>&1 | tail -5`
Expected: build succeeds

- [ ] **Step 11: Commit**

```bash
git add web/src/pages/Accounts.tsx web/src/pages/AccountDetail.tsx web/src/pages/PositionDetail.tsx web/src/pages/AssetAccounts.tsx web/src/pages/LiabilityAccounts.tsx web/src/components/assets/ web/src/components/accounts/
git commit -m "feat: translate Accounts pages and components"
```

---

### Task 10: Migrate Settings Page and Add Language Selector

**Files:**
- Modify: `web/src/pages/Settings.tsx`
- Modify: `web/src/components/settings/SettingsForm.tsx`

**Interfaces:**
- Consumes: `useTranslation('settings')` + `useTranslation('common')`, `useUpdateSettings()` hook
- Produces: Settings page with translated strings + language selector that saves to backend

- [ ] **Step 1: Migrate Settings.tsx**

Replace:
- `"Settings"` → `t('title')`
- `"Failed to load settings"` → `t('failedToLoad')`

- [ ] **Step 2: Migrate SettingsForm.tsx — existing strings**

Replace all existing strings with `t()` calls:
- `"System Configuration"` → `t('systemConfiguration')`
- `"Exchange Rate"` → `t('exchangeRate')`
- `"Base Currency"` → `t('baseCurrency')`
- `"Provider"` → `t('provider')`
- `"Sync Today"` → `t('syncToday')`
- etc.

- [ ] **Step 3: Add language selector to SettingsForm.tsx**

Add a new "Language" section at the top of the form:

```tsx
const { t, i18n } = useTranslation('settings');

// In the form, add before Exchange Rate section:
<Card>
  <CardHeader>
    <CardTitle>{t('language')}</CardTitle>
  </CardHeader>
  <CardContent>
    <Select
      value={formData.preferred_language}
      onValueChange={(value) => {
        setFormData({ ...formData, preferred_language: value });
        i18n.changeLanguage(value);
      }}
    >
      <SelectTrigger className="w-48">
        <SelectValue />
      </SelectTrigger>
      <SelectContent>
        <SelectItem value="en">{t('english')}</SelectItem>
        <SelectItem value="zh">{t('chinese')}</SelectItem>
      </SelectContent>
    </Select>
  </CardContent>
</Card>
```

- [ ] **Step 4: Verify build passes**

Run: `cd /Users/wei/aiproject/opencode/miniFi/web && npm run build 2>&1 | tail -5`
Expected: build succeeds

- [ ] **Step 5: Commit**

```bash
git add web/src/pages/Settings.tsx web/src/components/settings/SettingsForm.tsx
git commit -m "feat: translate Settings page and add language selector"
```

---

### Task 11: Migrate Rules Pages and Components

**Files:**
- Modify: `web/src/pages/Rules.tsx`
- Modify: `web/src/components/rules/RuleTypeList.tsx`
- Modify: `web/src/components/rules/RuleTypeForm.tsx`
- Modify: `web/src/components/rules/RuleInstanceList.tsx`
- Modify: `web/src/components/rules/RuleInstanceForm.tsx`

**Interfaces:**
- Consumes: `useTranslation('rules')` + `useTranslation('common')`
- Produces: All rules-related strings translated

- [ ] **Step 1: Migrate Rules.tsx**

Replace `"Rules Management"` → `t('title')`

- [ ] **Step 2: Migrate RuleTypeList.tsx**

Replace:
- `"Rule Types"` → `t('ruleTypes')`
- `"+ Add Rule Type"` → `t('addRuleType')`
- `"Default"` → `t('default')`
- `"Edit"` → `t('common:edit')`
- `"Delete"` → `t('common:delete')`

- [ ] **Step 3: Migrate RuleTypeForm.tsx**

Replace all form labels and placeholders:
- `"Edit Rule Type"` / `"Add Rule Type"` → `t('editRuleType')` / `t('addRuleType')`
- `"Rule ID (e.g. balance_below)"` → `t('ruleIdPlaceholder')`
- `"Rule Type"` → `t('ruleTypeLabel')`
- `"Threshold"` → `t('threshold')`
- etc.

- [ ] **Step 4: Migrate RuleInstanceList.tsx**

Replace:
- `"Rule Instances"` → `t('ruleInstances')`
- `"+ Add Instance"` → `t('addInstance')`
- `"Value:"` → `t('valueLabel')`

- [ ] **Step 5: Migrate RuleInstanceForm.tsx**

Replace:
- `"Edit Rule Instance"` / `"Add Rule Instance"` → `t('editRuleInstance')` / `t('addRuleInstance')`
- `"Select Account"` → `t('common:selectAccount')`
- `"Select Rule Type"` → `t('common:selectRuleType')`
- `"Value"` → `t('valueLabel')`

- [ ] **Step 6: Verify build passes**

Run: `cd /Users/wei/aiproject/opencode/miniFi/web && npm run build 2>&1 | tail -5`
Expected: build succeeds

- [ ] **Step 7: Commit**

```bash
git add web/src/pages/Rules.tsx web/src/components/rules/
git commit -m "feat: translate Rules pages and components"
```

---

### Task 12: Migrate Reports Page and Components

**Files:**
- Modify: `web/src/pages/Reports.tsx`
- Modify: `web/src/components/reports/ReportList.tsx`

**Interfaces:**
- Consumes: `useTranslation('reports')` + `useTranslation('common')`
- Produces: Reports-related strings translated

- [ ] **Step 1: Migrate Reports.tsx**

Replace `"Reports"` → `t('title')`

- [ ] **Step 2: Migrate ReportList.tsx**

Replace:
- `"Last generated:"` → `t('lastGenerated')`
- `"Never"` → `t('common:never')`
- `"View"` → `t('view')`
- `"Generate"` → `t('generate')`
- `"Export PDF"` → `t('exportPdf')`

- [ ] **Step 3: Verify build passes**

Run: `cd /Users/wei/aiproject/opencode/miniFi/web && npm run build 2>&1 | tail -5`
Expected: build succeeds

- [ ] **Step 4: Commit**

```bash
git add web/src/pages/Reports.tsx web/src/components/reports/ReportList.tsx
git commit -m "feat: translate Reports page and components"
```

---

### Task 13: Migrate Synchronizers Page

**Files:**
- Modify: `web/src/pages/Synchronizers.tsx`

**Interfaces:**
- Consumes: `useTranslation('sync')` + `useTranslation('common')`
- Produces: Synchronizers page with translated strings

- [ ] **Step 1: Migrate Synchronizers.tsx**

Replace all ~50 strings with `t()` calls. Key mappings:
- `"Synchronizers"` → `t('title')`
- `"Add Synchronizer"` → `t('addSynchronizer')`
- `"Sync Now"` → `t('common:syncNow')`
- `"History"` → `t('history')`
- `"Edit"` → `t('common:edit')`
- `"Delete"` → `t('common:delete')`
- Provider/query labels, form labels, dialog titles, confirmation prompts

- [ ] **Step 2: Verify build passes**

Run: `cd /Users/wei/aiproject/opencode/miniFi/web && npm run build 2>&1 | tail -5`
Expected: build succeeds

- [ ] **Step 3: Commit**

```bash
git add web/src/pages/Synchronizers.tsx
git commit -m "feat: translate Synchronizers page"
```

---

### Task 14: Migrate Import Components

**Files:**
- Modify: `web/src/components/import/ImportPreview.tsx`
- Modify: `web/src/components/import/ManualEntry.tsx`
- Modify: `web/src/components/import/FileUpload.tsx`
- Modify: `web/src/components/import/ImportHistory.tsx`

**Interfaces:**
- Consumes: `useTranslation('import')` + `useTranslation('common')`
- Produces: All import-related strings translated

- [ ] **Step 1: Migrate ImportPreview.tsx**

Replace:
- `"Import Preview"` → `t('importPreview')`
- `"records"` → `t('records')`
- `"Date"` → `t('dateColumn')`
- `"Description"` → `t('descriptionColumn')`
- `"Amount"` → `t('amountColumn')`
- `"Category"` → `t('categoryColumn')`
- `"Cancel"` → `t('common:cancel')`
- `"Confirm Import"` → `t('confirmImport')`

- [ ] **Step 2: Migrate ManualEntry.tsx**

Replace:
- `"Manual Entry"` → `t('manualEntry')`
- `"Asset Type"` → `t('assetTypeLabel')`
- `"Asset Name"` → `t('assetName')`
- `"Value"` → `t('valueLabel')`
- `"Currency"` → `t('currencyLabel')`
- `"Save Entry"` → `t('saveEntry')`

- [ ] **Step 3: Migrate FileUpload.tsx**

Replace:
- `"Drag & Drop CSV/PDF here"` → `t('dragDropCsvPdf')`
- `"or"` → `t('or')`
- `"Browse Files"` → `t('browseFiles')`

- [ ] **Step 4: Migrate ImportHistory.tsx**

Replace:
- `"Import History"` → `t('importHistory')`
- `"No import history"` → `t('noImportHistory')`
- `"records"` → `t('records')`
- `"success"` / `"failed"` → `t('success')` / `t('failed')`

- [ ] **Step 5: Verify build passes**

Run: `cd /Users/wei/aiproject/opencode/miniFi/web && npm run build 2>&1 | tail -5`
Expected: build succeeds

- [ ] **Step 6: Commit**

```bash
git add web/src/components/import/
git commit -m "feat: translate import components"
```

---

### Task 15: Migrate CountryCombobox

**Files:**
- Modify: `web/src/components/ui/country-combobox.tsx`

**Interfaces:**
- Consumes: `i18n.language` from i18next, `useTranslation('common')`
- Produces: CountryCombobox using i18n system instead of navigator.language

- [ ] **Step 1: Replace navigator.language with i18n.language**

In `country-combobox.tsx`:

1. Remove the `LOCALE` constant:
```typescript
// REMOVE:
const LOCALE: 'zh' | 'en' =
  typeof navigator !== 'undefined' && navigator.language.startsWith('zh') ? 'zh' : 'en';
```

2. Remove the `UI_STRINGS` constant:
```typescript
// REMOVE:
const UI_STRINGS = {
  zh: { search: '搜索国家…', empty: '未找到国家。' },
  en: { search: 'Search country…', empty: 'No country found.' },
} as const;
```

3. Add imports:
```typescript
import { useTranslation } from 'react-i18next';
import i18n from '@/i18n';
```

4. In component, use i18n:
```typescript
const { t } = useTranslation('common');
const LOCALE = i18n.language.startsWith('zh') ? 'zh' : 'en';
```

5. Replace UI_STRINGS usage:
- `UI_STRINGS[LOCALE].search` → `t('searchCountry')`
- `UI_STRINGS[LOCALE].empty` → `t('noCountryFound')`

- [ ] **Step 2: Verify build passes**

Run: `cd /Users/wei/aiproject/opencode/miniFi/web && npm run build 2>&1 | tail -5`
Expected: build succeeds

- [ ] **Step 3: Commit**

```bash
git add web/src/components/ui/country-combobox.tsx
git commit -m "feat: migrate CountryCombobox to use i18n system"
```

---

### Task 16: Final Verification

**Files:** None (verification only)

**Interfaces:**
- Consumes: all previous tasks
- Produces: confirmed working build, lint, and backend

- [ ] **Step 1: Run full build**

Run: `cd /Users/wei/aiproject/opencode/miniFi/web && npm run build`
Expected: build succeeds with no errors

- [ ] **Step 2: Run lint**

Run: `cd /Users/wei/aiproject/opencode/miniFi/web && npm run lint`
Expected: 0 warnings

- [ ] **Step 3: Run backend tests**

Run: `cd /Users/wei/aiproject/opencode/miniFi && python -m pytest tests/ -x --timeout=30 2>&1 | tail -20`
Expected: only the 3 pre-existing failures (test_load_rules_config, test_load_settings_config, test_rule_engine_get_default_value)

- [ ] **Step 4: Verify preferred_language round-trips through API**

Run: `cd /Users/wei/aiproject/opencode/miniFi && python -c "
from src.core.schemas import SettingsConfig
s = SettingsConfig(preferred_language='zh')
print(s.preferred_language)
s2 = SettingsConfig(preferred_language='invalid')
" 2>&1`
Expected: prints `zh`, then raises ValidationError

- [ ] **Step 5: Verify all translation keys exist in both en and zh**

Run: `cd /Users/wei/aiproject/opencode/miniFi/web && node -e "
const enFiles = ['common','dashboard','assets','liabilities','accounts','settings','rules','reports','sync','import'];
const zhFiles = ['common','dashboard','assets','liabilities','accounts','settings','rules','reports','sync','import'];
let missing = [];
for (const f of enFiles) {
  const en = require('./src/i18n/en/' + f + '.json');
  const zh = require('./src/i18n/zh/' + f + '.json');
  for (const key of Object.keys(en)) {
    if (!(key in zh)) missing.push(f + ': ' + key);
  }
  for (const key of Object.keys(zh)) {
    if (!(key in en)) missing.push(f + ' (zh extra): ' + key);
  }
}
if (missing.length) { console.log('Missing keys:'); missing.forEach(m => console.log('  ' + m)); process.exit(1); }
console.log('All keys match!');
"`
Expected: `All keys match!`

- [ ] **Step 6: Final commit (if any fixes needed)**

```bash
git add -A
git commit -m "fix: address verification issues"
```
