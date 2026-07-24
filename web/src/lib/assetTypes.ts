export interface AssetType {
  name: string;
  icon: string;
  description: string;
  negative?: boolean;
}

export interface AssetTypesConfig {
  asset_types: Record<string, AssetType>;
}

export function getAssetTypesSorted(config: AssetTypesConfig): Array<{ key: string } & AssetType> {
  return Object.entries(config.asset_types).map(([key, value]) => ({ key, ...value }));
}

// === Back-compat helpers (deprecated — for transition only) ===
// These synthesize the old group view client-side from the new flat asset_types config.
// Pages using getGroupsSorted / getAssetTypesByGroup will keep compiling until Task 7 rewrites them.

export interface AssetGroup {
  name: string;
  icon: string;
  order: number;
}

export interface GroupedAssetType {
  key: string;
  name: string;
  group: string;
  description: string;
  negative?: boolean;
}

const DEFAULT_GROUP_MAP: Record<string, { name: string; icon: string; order: number }> = {
  cash:       { name: 'Cash',       icon: 'banknote',    order: 1 },
  equity:     { name: 'Equity',     icon: 'trending-up', order: 2 },
  property:   { name: 'Property',   icon: 'home',        order: 3 },
  insurance:  { name: 'Insurance',  icon: 'shield',      order: 4 },
  liability:  { name: 'Liability',   icon: 'credit-card', order: 5 },
};

export function getGroupsSorted(_config: AssetTypesConfig): Array<{ key: string } & AssetGroup> {
  return Object.entries(DEFAULT_GROUP_MAP)
    .map(([key, g]) => ({ key, ...g }))
    .sort((a, b) => (a.order ?? 0) - (b.order ?? 0));
}

export function getAssetTypesByGroup(config: AssetTypesConfig): Record<string, Array<GroupedAssetType>> {
  const result: Record<string, Array<GroupedAssetType>> = {};
  Object.entries(config.asset_types).forEach(([key, at]) => {
    const group = key in DEFAULT_GROUP_MAP ? key : 'cash';
    if (!result[group]) result[group] = [];
    result[group].push({ key, name: at.name, group, description: at.description, negative: at.negative });
  });
  return result;
}