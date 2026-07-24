import { useQuery } from '@tanstack/react-query';
import { api } from '../lib/api';

export interface LiabilityTypeData {
  name: string;
  icon: string;
  description: string;
  negative: boolean;
}

export interface LiabilityTypesData {
  liability_types: Record<string, LiabilityTypeData>;
}

export function useLiabilityTypes() {
  return useQuery<LiabilityTypesData>({
    queryKey: ['liabilityTypes'],
    queryFn: () => api.liabilityTypes.get() as Promise<LiabilityTypesData>,
  });
}
