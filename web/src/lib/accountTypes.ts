export interface AccountType {
  name: string;
  asset_type: string;
  description: string;
}

export interface AccountTypesConfig {
  account_types: Record<string, AccountType>;
}

export function getAccountTypesSorted(config: AccountTypesConfig): Array<{ key: string } & AccountType> {
  return Object.entries(config.account_types).map(([key, value]) => ({ key, ...value }));
}