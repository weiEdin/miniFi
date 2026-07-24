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
