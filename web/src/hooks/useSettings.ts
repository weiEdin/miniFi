import { useQuery, useMutation, useQueryClient } from '@tanstack/react-query';
import { api } from '../lib/api';

export interface Settings {
  base_currency: string;
  supported_currencies: string[];
  fx_provider: string;
  preferred_language: string;
  health_score: {
    weights: {
      liquidity: number;
      cashflow: number;
      debt: number;
      concentration: number;
      staleness: number;
      action: number;
    };
    status_weights: {
      green: number;
      yellow: number;
      red: number;
    };
  };
  transfer_matching: {
    enabled: boolean;
    rules: any[];
  };
}

export function useSettings() {
  return useQuery<Settings>({
    queryKey: ['settings'],
    queryFn: () => api.settings.get() as Promise<Settings>,
  });
}

export function useUpdateSettings() {
  const queryClient = useQueryClient();
  return useMutation({
    mutationFn: (data: Settings) => api.settings.update(data),
    onSuccess: () => {
      queryClient.invalidateQueries({ queryKey: ['settings'] });
    },
  });
}
