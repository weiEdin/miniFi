import { useQuery } from '@tanstack/react-query';
import { api } from '../lib/api';

export interface AccountData {
  id: string;
  name: string;
  institution: string;
  country: string;
  account_type: string;
  currency: string;
  detail: string;
  owner: string;
  is_active: boolean;
  account_number: string;
  sort_code: string;
  balance: number;
  synchronizer_id: string | null;
  created_at: string;
  updated_at?: string | null;
}

export interface AccountsData {
  accounts: AccountData[];
}

export function useAccounts() {
  return useQuery<AccountsData>({
    queryKey: ['accounts'],
    queryFn: () => api.accounts.list() as Promise<AccountsData>,
  });
}

export function useAccount(id: string) {
  return useQuery<AccountData>({
    queryKey: ['account', id],
    queryFn: () => api.accounts.get(id) as Promise<AccountData>,
    enabled: !!id,
  });
}

export { useAccounts as useAssets };
