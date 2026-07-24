import { useQuery } from '@tanstack/react-query';
import { api } from '../lib/api';
import type { LatestRatesResponse } from '../lib/api';

interface CurrencyBreakdown {
  original: number;
  converted: number;
}

interface DashboardData {
  net_worth: number;
  net_worth_currency: string;
  cash_balance: number;
  total_assets: number;
  total_liabilities: number;
  account_count: number;
  position_count: number;
  asset_count: number;
  liability_count: number;
  assets_by_currency: Record<string, CurrencyBreakdown>;
  liabilities_by_currency: Record<string, CurrencyBreakdown>;
  health_score: number;
  health_status: string;
}

export function useDashboard() {
  return useQuery<DashboardData>({
    queryKey: ['dashboard'],
    queryFn: () => api.dashboard.get() as Promise<DashboardData>,
  });
}

export function useLatestRates() {
  return useQuery<LatestRatesResponse>({
    queryKey: ['fx-rates', 'latest'],
    queryFn: () => api.fxRates.getLatest(),
  });
}

export function getConversionRate(
  rates: Record<string, Record<string, number>> | undefined,
  from: string,
  to: string,
): number {
  if (!rates || from === to) return 1;
  if (rates[from]?.[to] !== undefined) return rates[from][to];
  if (rates[to]?.[from] !== undefined) return 1 / rates[to][from];
  return 1;
}