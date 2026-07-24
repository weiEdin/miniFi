import { useQuery } from '@tanstack/react-query';
import { api } from '../lib/api';
import type { AccountData } from './useAccounts';

export function useAccount(id: string) {
  return useQuery<AccountData>({
    queryKey: ['account', id],
    queryFn: () => api.accounts.get(id) as Promise<AccountData>,
  });
}
