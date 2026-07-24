import { useQuery } from '@tanstack/react-query';
import { api } from '../lib/api';
import type { AccountTypesConfig } from '../lib/accountTypes';

export function useAccountTypes() {
  return useQuery<AccountTypesConfig>({
    queryKey: ['accountTypes'],
    queryFn: () => api.accountTypes.get() as Promise<AccountTypesConfig>,
  });
}