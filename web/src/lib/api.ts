const API_BASE = '/api';

export async function fetchApi<T>(endpoint: string, options?: RequestInit): Promise<T> {
  const response = await fetch(`${API_BASE}${endpoint}`, {
    ...options,
    headers: {
      'Content-Type': 'application/json',
      ...options?.headers,
    },
  });

  if (!response.ok) {
    const errorBody = await response.json().catch(() => null);
    const detail = errorBody?.detail || response.statusText;
    throw { detail, status: response.status };
  }

  return response.json();
}

export interface FxRate {
  id: string;
  date: string;
  from_currency: string;
  to_currency: string;
  rate: number;
}

export interface LatestRatesResponse {
  date: string | null;
  rates: Record<string, Record<string, number>>;
}

export interface SyncRatesResponse {
  synced_at: string;
  base_currency: string;
  rates_count: number;
}

export const api = {
  dashboard: {
    get: () => fetchApi('/dashboard'),
  },
  health: {
    get: () => fetchApi('/health'),
  },
  accounts: {
    list: () => fetchApi('/accounts'),
    get: (id: string) => fetchApi(`/accounts/${id}`),
    create: (data: any) => fetchApi('/accounts', { method: 'POST', body: JSON.stringify(data) }),
    update: (id: string, data: any) => fetchApi(`/accounts/${id}`, { method: 'PUT', body: JSON.stringify(data) }),
    deactivate: (id: string) => fetchApi(`/accounts/${id}/deactivate`, { method: 'PUT' }),
    activate: (id: string) => fetchApi(`/accounts/${id}/activate`, { method: 'PUT' }),
    delete: (id: string) => fetchApi(`/accounts/${id}`, { method: 'DELETE' }),
    positions: (id: string) => fetchApi(`/accounts/${id}/positions`),
  },
  positions: {
    list: (accountId?: string) => fetchApi(`/positions${accountId ? `?account_id=${accountId}` : ''}`),
    get: (id: string) => fetchApi(`/positions/${id}`),
    create: (data: any) => fetchApi('/positions', { method: 'POST', body: JSON.stringify(data) }),
    update: (id: string, data: any) => fetchApi(`/positions/${id}`, { method: 'PUT', body: JSON.stringify(data) }),
    delete: (id: string) => fetchApi(`/positions/${id}`, { method: 'DELETE' }),
    history: (id: string, days?: number) => fetchApi(`/positions/${id}/history${days ? `?days=${days}` : ''}`),
    addHistory: (id: string, date: string, value: number) =>
      fetchApi(`/positions/${id}/history`, { method: 'POST', body: JSON.stringify({ date, value }) }),
    deleteHistory: (id: string, date: string) =>
      fetchApi(`/positions/${id}/history/${date}`, { method: 'DELETE' }),
  },
  ruleTypes: {
    list: () => fetchApi('/rule-types'),
    create: (data: any) => fetchApi('/rule-types', { method: 'POST', body: JSON.stringify(data) }),
    update: (id: string, data: any) => fetchApi(`/rule-types/${id}`, { method: 'PUT', body: JSON.stringify(data) }),
    delete: (id: string) => fetchApi(`/rule-types/${id}`, { method: 'DELETE' }),
  },
  ruleInstances: {
    list: (accountId?: string) => fetchApi(`/rule-instances${accountId ? `?account_id=${accountId}` : ''}`),
    create: (data: any) => fetchApi('/rule-instances', { method: 'POST', body: JSON.stringify(data) }),
    update: (id: string, data: any) => fetchApi(`/rule-instances/${id}`, { method: 'PUT', body: JSON.stringify(data) }),
    delete: (id: string) => fetchApi(`/rule-instances/${id}`, { method: 'DELETE' }),
  },
  import: {
    upload: (file: File, accountId: string) => {
      const formData = new FormData();
      formData.append('file', file);
      formData.append('account_id', accountId);
      return fetch(`${API_BASE}/upload`, { method: 'POST', body: formData }).then(r => r.json());
    },
  },
  reports: {
    list: () => fetchApi('/reports'),
  },
  rules: {
    list: () => fetchApi('/rules'),
    update: (id: string, data: any) => fetchApi(`/rules/${id}`, { method: 'PUT', body: JSON.stringify(data) }),
  },
  assetTypes: {
    get: () => fetchApi('/asset-types'),
  },
  liabilityTypes: {
    get: () => fetchApi('/liability-types'),
  },
  accountTypes: {
    get: () => fetchApi('/account-types'),
  },
  commodityTypes: {
    get: () => fetchApi('/commodity-types'),
  },
  settings: {
    get: () => fetchApi('/settings'),
    update: (data: any) => fetchApi('/settings', { method: 'PUT', body: JSON.stringify(data) }),
  },
  synchronizers: {
    list: () => fetchApi('/synchronizers'),
    get: (id: string) => fetchApi(`/synchronizers/${id}`),
    create: (data: any) => fetchApi('/synchronizers', { method: 'POST', body: JSON.stringify(data) }),
    update: (id: string, data: any) => fetchApi(`/synchronizers/${id}`, { method: 'PUT', body: JSON.stringify(data) }),
    delete: (id: string) => fetchApi(`/synchronizers/${id}`, { method: 'DELETE' }),
    preview: (id: string) => fetchApi(`/synchronizers/${id}/sync`, { method: 'POST', body: JSON.stringify({ confirm: false }) }),
    sync: (id: string) => fetchApi(`/synchronizers/${id}/sync?confirm=true`, { method: 'POST' }),
    history: (id: string) => fetchApi(`/synchronizers/${id}/history`),
  },
  fxRates: {
    list: (date?: string) => fetchApi<FxRate[]>(`/fx-rates${date ? `?date=${date}` : ''}`),
    getLatest: () => fetchApi<LatestRatesResponse>('/fx-rates/latest'),
    sync: (baseCurrency: string = 'CNY') => fetchApi<SyncRatesResponse>(`/fx-rates/sync?base_currency=${baseCurrency}`, { method: 'POST' }),
  },
};
