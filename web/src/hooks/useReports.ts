import { useQuery } from '@tanstack/react-query';
import { api } from '../lib/api';

export interface Report {
  id: string;
  name: string;
  last_generated: string | null;
  status: string;
}

export function useReports() {
  return useQuery<Report[]>({
    queryKey: ['reports'],
    queryFn: async () => {
      const res = await api.reports.list() as { reports: Report[] };
      return res.reports;
    },
  });
}
