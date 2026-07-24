### Task 7.3: Create AccountDetail page

**Files:**
- Create: `web/src/pages/AccountDetail.tsx`
- Create: `web/src/components/assets/AccountDetail.tsx`
- Create: `web/src/hooks/useAccount.ts`

**Interfaces:**
- Consumes: `api.accounts.get()`, `api.accounts.assets()`, `api.accounts.snapshots()`
- Produces: AccountDetail page

- [ ] **Step 1: Create useAccount hook**

```typescript
// web/src/hooks/useAccount.ts
import { useQuery } from '@tanstack/react-query';
import { api } from '../lib/api';

export function useAccount(id: string) {
  return useQuery({
    queryKey: ['account', id],
    queryFn: () => api.accounts.get(id),
  });
}

export function useAccountAssets(id: string) {
  return useQuery({
    queryKey: ['account-assets', id],
    queryFn: () => api.accounts.assets(id),
  });
}

export function useAccountSnapshots(id: string, days?: number) {
  return useQuery({
    queryKey: ['account-snapshots', id, days],
    queryFn: () => api.accounts.snapshots(id, days),
  });
}
```

- [ ] **Step 2: Create AccountDetail page**

```tsx
// web/src/pages/AccountDetail.tsx
import { useParams, useNavigate } from 'react-router-dom';
import { useAccount, useAccountAssets, useAccountSnapshots } from '../hooks/useAccount';
import { Card, CardContent, CardHeader, CardTitle } from '../components/ui/card';
import { Button } from '../components/ui/button';
import { LineChart, Line, XAxis, YAxis, Tooltip, ResponsiveContainer } from 'recharts';
import { Skeleton } from '../components/ui/skeleton';

export function AccountDetail() {
  const { id } = useParams<{ id: string }>();
  const navigate = useNavigate();
  
  const { data: account, isLoading: accountLoading } = useAccount(id!);
  const { data: assetsData, isLoading: assetsLoading } = useAccountAssets(id!);
  const { data: snapshotsData, isLoading: snapshotsLoading } = useAccountSnapshots(id!, 30);

  if (accountLoading || assetsLoading || snapshotsLoading) {
    return (
      <div className="space-y-6">
        <Skeleton className="h-32" />
        <Skeleton className="h-64" />
      </div>
    );
  }

  const assets = assetsData?.assets || [];
  const snapshots = snapshotsData?.snapshots || [];

  return (
    <div className="space-y-6">
      <div className="flex items-center gap-4">
        <Button variant="ghost" onClick={() => navigate('/assets')}>
          ← Back
        </Button>
        <h1 className="text-2xl font-bold">{account?.name}</h1>
      </div>

      <Card>
        <CardHeader>
          <CardTitle>Account Info</CardTitle>
        </CardHeader>
        <CardContent>
          <div className="grid grid-cols-2 md:grid-cols-4 gap-4">
            <div>
              <div className="text-sm text-muted-foreground">Balance</div>
              <div className="text-2xl font-bold">
                {new Intl.NumberFormat('en-US', {
                  style: 'currency',
                  currency: account?.currency,
                }).format(assets.reduce((sum: number, a: any) => sum + a.market_value, 0))}
              </div>
            </div>
            <div>
              <div className="text-sm text-muted-foreground">Currency</div>
              <div className="text-2xl font-bold">{account?.currency}</div>
            </div>
            <div>
              <div className="text-sm text-muted-foreground">Domain</div>
              <div className="text-2xl font-bold">{account?.domain}</div>
            </div>
            <div>
              <div className="text-sm text-muted-foreground">Assets</div>
              <div className="text-2xl font-bold">{assets.length}</div>
            </div>
          </div>
        </CardContent>
      </Card>

      <Card>
        <CardHeader>
          <CardTitle>Assets</CardTitle>
        </CardHeader>
        <CardContent>
          <div className="space-y-4">
            {assets.map((asset: any) => (
              <div key={asset.id} className="flex items-center justify-between p-4 border rounded-lg">
                <div>
                  <div className="font-medium">{asset.name}</div>
                  <div className="text-sm text-muted-foreground">{asset.asset_type}</div>
                </div>
                <div className="text-right">
                  <div className="font-medium">
                    {new Intl.NumberFormat('en-US', {
                      style: 'currency',
                      currency: asset.currency,
                    }).format(asset.market_value)}
                  </div>
                  <div className="text-sm text-muted-foreground">{asset.last_updated}</div>
                </div>
              </div>
            ))}
            <Button variant="outline" className="w-full">+ Add Asset</Button>
          </div>
        </CardContent>
      </Card>

      {snapshots.length > 0 && (
        <Card>
          <CardHeader>
            <CardTitle>Balance Trend (30 days)</CardTitle>
          </CardHeader>
          <CardContent>
            <ResponsiveContainer width="100%" height={300}>
              <LineChart data={snapshots}>
                <XAxis dataKey="date" />
                <YAxis />
                <Tooltip />
                <Line type="monotone" dataKey="market_value" stroke="#6366F1" strokeWidth={2} />
              </LineChart>
            </ResponsiveContainer>
          </CardContent>
        </Card>
      )}
    </div>
  );
}
```

- [ ] **Step 3: Update App.tsx with route**

```tsx
// web/src/App.tsx - add route
import { AccountDetail } from './pages/AccountDetail';

// In Routes:
<Route path="/accounts/:id" element={<AccountDetail />} />
```

- [ ] **Step 4: Commit**

```bash
git add web/src/
git commit -m "feat: create AccountDetail page"
```

