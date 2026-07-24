### Task 7.2: Create Assets page with tabs

**Files:**
- Create: `web/src/pages/Assets.tsx`
- Modify: `web/src/App.tsx` (add route)

**Interfaces:**
- Consumes: `useAssets()`, AccountList
- Produces: Assets page with tabs

- [ ] **Step 1: Create Assets page**

```tsx
// web/src/pages/Assets.tsx
import { useState } from 'react';
import { useAssets } from '../hooks/useAssets';
import { AccountList } from '../components/assets/AccountList';
import { Tabs, TabsContent, TabsList, TabsTrigger } from '../components/ui/tabs';
import { Button } from '../components/ui/button';
import { useNavigate } from 'react-router-dom';

const domainTabs = [
  { value: 'cash', label: 'Cash', domains: ['UK_OPERATIONS', 'CHINA_LIVING'] },
  { value: 'investment', label: 'Investment', domains: ['UK_INVESTMENTS', 'GLOBAL_SAVINGS'] },
  { value: 'property', label: 'Property', domains: ['UK_INVESTMENTS'] },
  { value: 'liability', label: 'Liability', domains: [] },
];

export function Assets() {
  const { data, isLoading } = useAssets();
  const [activeTab, setActiveTab] = useState('cash');
  const navigate = useNavigate();

  if (isLoading) {
    return <div>Loading...</div>;
  }

  const accounts = data?.accounts || [];
  const activeDomains = domainTabs.find(t => t.value === activeTab)?.domains || [];
  
  const filteredAccounts = activeTab === 'liability'
    ? accounts.filter((a: any) => a.asset_type === 'liability')
    : accounts.filter((a: any) => activeDomains.includes(a.domain));

  return (
    <div className="space-y-6">
      <div className="flex items-center justify-between">
        <h1 className="text-2xl font-bold">Assets</h1>
        <Button onClick={() => navigate('/accounts/new')}>+ Add Account</Button>
      </div>
      
      <Tabs value={activeTab} onValueChange={setActiveTab}>
        <TabsList>
          {domainTabs.map((tab) => (
            <TabsTrigger key={tab.value} value={tab.value}>
              {tab.label}
            </TabsTrigger>
          ))}
        </TabsList>
        
        <TabsContent value={activeTab} className="mt-6">
          <AccountList
            accounts={filteredAccounts}
            onViewDetails={(id) => navigate(`/accounts/${id}`)}
          />
        </TabsContent>
      </Tabs>
    </div>
  );
}
```

- [ ] **Step 2: Update App.tsx with route**

```tsx
// web/src/App.tsx
import { BrowserRouter, Routes, Route } from 'react-router-dom';
import { QueryClient, QueryClientProvider } from '@tanstack/react-query';
import { Dashboard } from './pages/Dashboard';
import { Assets } from './pages/Assets';

const queryClient = new QueryClient();

function App() {
  return (
    <QueryClientProvider client={queryClient}>
      <BrowserRouter>
        <div className="min-h-screen bg-background">
          <Routes>
            <Route path="/" element={<Dashboard />} />
            <Route path="/assets" element={<Assets />} />
          </Routes>
        </div>
      </BrowserRouter>
    </QueryClientProvider>
  );
}

export default App;
```

- [ ] **Step 3: Commit**

```bash
git add web/src/
git commit -m "feat: create Assets page with tabs"
```

