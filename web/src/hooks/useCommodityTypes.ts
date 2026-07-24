import { useQuery } from '@tanstack/react-query';
import { api } from '../lib/api';
import type { CommodityTypesConfig } from '../lib/commodityTypes';

export function useCommodityTypes() {
  return useQuery<CommodityTypesConfig>({
    queryKey: ['commodityTypes'],
    queryFn: () => api.commodityTypes.get() as Promise<CommodityTypesConfig>,
  });
}