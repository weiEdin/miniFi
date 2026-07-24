### Task 6.1: Create Dashboard page with NetWorthCard

**Files:**
- Create: `web/src/pages/Dashboard.tsx`
- Create: `web/src/components/dashboard/NetWorthCard.tsx`
- Create: `web/src/hooks/useDashboard.ts`

**Interfaces:**
- Consumes: `api.dashboard.get()`
- Produces: Dashboard page component

- [ ] **Step 1: Create useDashboard hook**

```typescript
// web/src/hooks/useDashboard.ts
import { useQuery } from '@tanstack/react-query';
import { api } from '../lib/api';

export function useDashboard() {
  return useQuery({
    queryKey: ['dashboard'],
    queryFn: () => api.dashboard.get(),
  });
}
```

- [ ] **Step 2: Create NetWorthCard component**

```tsx
// web/src/components/dashboard/NetWorthCard.tsx
import { Card, CardContent, CardHeader, CardTitle } from '../ui/card';

interface NetWorthCardProps {
  netWorth: number;
  currency: string;
}

export function NetWorthCard({ netWorth, currency }: NetWorthCardProps) {
  const formatted = new Intl.NumberFormat('en-US', {
    style: 'currency',
    currency: currency,
    minimumFractionDigits: 0,
    maximumFractionDigits: 0,
  }).format(netWorth);

  return (
    <Card>
      <CardHeader>
        <CardTitle className="text-sm font-medium text-muted-foreground">
          Net Worth
        </CardTitle>
      </CardHeader>
      <CardContent>
        <div className="text-4xl font-bold">{formatted}</div>
      </CardContent>
    </Card>
  );
}
```

- [ ] **Step 3: Create Dashboard page**

```tsx
// web/src/pages/Dashboard.tsx
import { useDashboard } from '../hooks/useDashboard';
import { NetWorthCard } from '../components/dashboard/NetWorthCard';
import { Card, CardContent, CardHeader, CardTitle } from '../components/ui/card';
import { Skeleton } from '../components/ui/skeleton';

export function Dashboard() {
  const { data, isLoading, error } = useDashboard();

  if (isLoading) {
    return (
      <div className="space-y-6">
        <Skeleton className="h-32" />
        <Skeleton className="h-32" />
      </div>
    );
  }

  if (error) {
    return <div className="text-red-500">Error loading dashboard</div>;
  }

  return (
    <div className="space-y-6">
      <NetWorthCard
        netWorth={data.net_worth}
        currency={data.net_worth_currency}
      />
      
      <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-3 gap-4">
        <Card>
          <CardHeader>
            <CardTitle className="text-sm font-medium text-muted-foreground">
              Health Score
            </CardTitle>
          </CardHeader>
          <CardContent>
            <div className="text-4xl font-bold">{data.health_score}</div>
            <div className="text-sm text-muted-foreground">{data.health_status}</div>
          </CardContent>
        </Card>
        
        <Card>
          <CardHeader>
            <CardTitle className="text-sm font-medium text-muted-foreground">
              Accounts
            </CardTitle>
          </CardHeader>
          <CardContent>
            <div className="text-4xl font-bold">{data.account_count}</div>
          </CardContent>
        </Card>
        
        <Card>
          <CardHeader>
            <CardTitle className="text-sm font-medium text-muted-foreground">
              Assets
            </CardTitle>
          </CardHeader>
          <CardContent>
            <div className="text-4xl font-bold">{data.asset_count}</div>
          </CardContent>
        </Card>
      </div>
    </div>
  );
}
```

- [ ] **Step 4: Commit**

```bash
git add web/src/
git commit -m "feat: create Dashboard page with NetWorthCard"
```

