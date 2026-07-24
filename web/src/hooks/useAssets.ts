// Back-compat shim — re-exports useAccounts under the legacy useAssets name.
// Pages still importing from '../hooks/useAssets' will keep working until Task 7 rewrites them.
export { useAccounts, useAccounts as useAssets } from './useAccounts';
export type { AccountData, AccountsData } from './useAccounts';