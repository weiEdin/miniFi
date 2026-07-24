### Task 5.5: Create project structure

**Files:**
- Create: `web/src/pages/` directory
- Create: `web/src/components/dashboard/` directory
- Create: `web/src/components/assets/` directory
- Create: `web/src/components/import/` directory
- Create: `web/src/components/reports/` directory
- Create: `web/src/components/rules/` directory
- Create: `web/src/components/layout/` directory
- Create: `web/src/hooks/` directory
- Create: `web/src/stores/` directory
- Create: `web/src/lib/` directory

**Interfaces:**
- Consumes: None
- Produces: Project structure

- [ ] **Step 1: Create directories**

```bash
cd /Users/wei/aiproject/opencode/miniFi/web
mkdir -p src/pages
mkdir -p src/components/dashboard
mkdir -p src/components/assets
mkdir -p src/components/import
mkdir -p src/components/reports
mkdir -p src/components/rules
mkdir -p src/components/layout
mkdir -p src/hooks
mkdir -p src/stores
mkdir -p src/lib
```

- [ ] **Step 2: Create API client**

```typescript
// web/src/lib/api.ts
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
    throw new Error(`API error: ${response.statusText}`);
  }
  
  return response.json();
}

export const api = {
  dashboard: {
    get: () => fetchApi('/dashboard'),
  },
  health: {
    get: () => fetchApi('/health'),
  },
  assets: {
    list: () => fetchApi('/assets'),
    create: (data: any) => fetchApi('/assets', { method: 'POST', body: JSON.stringify(data) }),
    update: (id: string, data: any) => fetchApi(`/assets/${id}`, { method: 'PUT', body: JSON.stringify(data) }),
    delete: (id: string) => fetchApi(`/assets/${id}`, { method: 'DELETE' }),
  },
  accounts: {
    list: () => fetchApi('/accounts'),
    get: (id: string) => fetchApi(`/accounts/${id}`),
    create: (data: any) => fetchApi('/accounts', { method: 'POST', body: JSON.stringify(data) }),
    update: (id: string, data: any) => fetchApi(`/accounts/${id}`, { method: 'PUT', body: JSON.stringify(data) }),
    delete: (id: string) => fetchApi(`/accounts/${id}`, { method: 'DELETE' }),
    assets: (id: string) => fetchApi(`/accounts/${id}/assets`),
    snapshots: (id: string, days?: number) => fetchApi(`/accounts/${id}/snapshots${days ? `?days=${days}` : ''}`),
    rules: (id: string) => fetchApi(`/accounts/${id}/rules`),
    updateRules: (id: string, data: any) => fetchApi(`/accounts/${id}/rules`, { method: 'PUT', body: JSON.stringify(data) }),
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
};
```

- [ ] **Step 3: Commit**

```bash
git add web/src/
git commit -m "feat: create project structure and API client"
```

---

## Phase 6: Dashboard Page

