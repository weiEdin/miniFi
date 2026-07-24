import { useQuery } from '@tanstack/react-query';
import { api } from '../lib/api';
import type { AssetTypesConfig } from '../lib/assetTypes';

export function useAssetTypes() {
  return useQuery<AssetTypesConfig>({
    queryKey: ['assetTypes'],
    queryFn: () => api.assetTypes.get() as Promise<AssetTypesConfig>,
  });
}