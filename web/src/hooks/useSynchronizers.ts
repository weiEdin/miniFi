import { useQuery, useMutation, useQueryClient } from '@tanstack/react-query';
import { api } from '../lib/api';

export interface SynchronizerConfig {
  id: string;
  name: string;
  provider: string;
  token: string;
  query_id: string;
  url: string;
  account_id: string | null;
  account_name: string | null;
  is_active: boolean;
  last_sync_at: string | null;
  last_sync_status: string | null;
  last_sync_error: string | null;
  cached_reference_code: string | null;
  cached_reference_code_expires_at: string | null;
  created_at: string;
  updated_at: string | null;
}

export interface SyncResult {
  status: string;
  created: number;
  updated: number;
  deleted: number;
  errors: string[];
}

export interface SyncPreview {
  account_id: string;
  account_name: string;
  account_exists: boolean;
  account_action: 'create' | 'update';
  date: string;
  positions: Array<{ name: string; value: number; currency: string }>;
  will_create_account: boolean;
  will_create_positions: Array<{ name: string; value: number; currency: string }>;
  will_update_positions: Array<{ name: string; value: number; currency: string }>;
  will_delete_positions: Array<{ name: string }>;
}

export function useSynchronizers() {
  return useQuery<{ synchronizers: SynchronizerConfig[] }>({
    queryKey: ['synchronizers'],
    queryFn: () => api.synchronizers.list() as Promise<{ synchronizers: SynchronizerConfig[] }>,
  });
}

export function useSynchronizer(id: string) {
  return useQuery<SynchronizerConfig>({
    queryKey: ['synchronizers', id],
    queryFn: () => api.synchronizers.get(id) as Promise<SynchronizerConfig>,
    enabled: !!id,
  });
}

export function useCreateSynchronizer() {
  const queryClient = useQueryClient();
  return useMutation({
    mutationFn: (data: Partial<SynchronizerConfig>) => api.synchronizers.create(data),
    onSuccess: () => {
      queryClient.invalidateQueries({ queryKey: ['synchronizers'] });
    },
  });
}

export function useUpdateSynchronizer() {
  const queryClient = useQueryClient();
  return useMutation({
    mutationFn: ({ id, data }: { id: string; data: Partial<SynchronizerConfig> }) =>
      api.synchronizers.update(id, data),
    onSuccess: () => {
      queryClient.invalidateQueries({ queryKey: ['synchronizers'] });
    },
  });
}

export function useDeleteSynchronizer() {
  const queryClient = useQueryClient();
  return useMutation({
    mutationFn: (id: string) => api.synchronizers.delete(id),
    onSuccess: () => {
      queryClient.invalidateQueries({ queryKey: ['synchronizers'] });
    },
  });
}

export function usePreviewSynchronizer() {
  return useMutation({
    mutationFn: (id: string) => api.synchronizers.preview(id) as Promise<{ status: string; preview: SyncPreview }>,
  });
}

export function useSyncSynchronizer() {
  const queryClient = useQueryClient();
  return useMutation({
    mutationFn: (id: string) => api.synchronizers.sync(id) as Promise<SyncResult>,
    onSuccess: () => {
      queryClient.invalidateQueries({ queryKey: ['synchronizers'] });
    },
  });
}

export interface SyncHistoryEntry {
  id: string;
  synced_at: string;
  account_id: string | null;
  account_name: string | null;
  positions_count: number;
  created_count: number;
  updated_count: number;
  deleted_count: number;
  positions_summary: Array<{ name: string; value: number; currency: string }>;
}

export function useSyncHistory(id: string) {
  return useQuery<{ history: SyncHistoryEntry[] }>({
    queryKey: ['synchronizers', id, 'history'],
    queryFn: () => api.synchronizers.history(id) as Promise<{ history: SyncHistoryEntry[] }>,
    enabled: !!id,
  });
}
