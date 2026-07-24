import { useQuery } from '@tanstack/react-query';
import { api } from '../lib/api';

export interface HealthDimension {
  dimension: string;
  score: number;
  status: 'green' | 'yellow' | 'red';
  confidence: string;
  message: string;
}

interface HealthData {
  overall_score: number;
  overall_status: string;
  confidence: string;
  dimensions: HealthDimension[];
}

export function useHealth() {
  return useQuery<HealthData>({
    queryKey: ['health'],
    queryFn: () => api.health.get() as Promise<HealthData>,
  });
}
