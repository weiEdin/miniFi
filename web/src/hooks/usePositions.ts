import { useQuery } from '@tanstack/react-query';
import { api } from '../lib/api';

export interface PositionData {
  id: string;
  account_id: string;
  name: string;
  type: string;
  asset_type: string | null;
  liability_type: string | null;
  value: number;
  currency: string;
  memo: string;
  interest_rate: number | null;
  created_at: string;
  updated_at?: string | null;
}

export interface PositionsData {
  positions: PositionData[];
}

export interface PositionHistoryEntry {
  value: number;
  date: string;
}

export interface PositionHistoryData {
  history: PositionHistoryEntry[];
}

export function usePositions(accountId?: string) {
  return useQuery<PositionsData>({
    queryKey: ['positions', accountId],
    queryFn: () => api.positions.list(accountId) as Promise<PositionsData>,
  });
}

export function usePosition(id: string) {
  return useQuery<PositionData>({
    queryKey: ['position', id],
    queryFn: () => api.positions.get(id) as Promise<PositionData>,
  });
}

export function usePositionHistory(id: string, days: number = 30) {
  return useQuery<PositionHistoryData>({
    queryKey: ['position-history', id, days],
    queryFn: () => api.positions.history(id, days) as Promise<PositionHistoryData>,
  });
}
