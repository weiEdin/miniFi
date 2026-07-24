### Task 6.2: Create HealthGrid component

**Files:**
- Create: `web/src/components/dashboard/HealthGrid.tsx`
- Create: `web/src/hooks/useHealth.ts`

**Interfaces:**
- Consumes: `api.health.get()`
- Produces: HealthGrid component

- [ ] **Step 1: Create useHealth hook**

```typescript
// web/src/hooks/useHealth.ts
import { useQuery } from '@tanstack/react-query';
import { api } from '../lib/api';

export function useHealth() {
  return useQuery({
    queryKey: ['health'],
    queryFn: () => api.health.get(),
  });
}
```

- [ ] **Step 2: Create HealthGrid component**

```tsx
// web/src/components/dashboard/HealthGrid.tsx
import { Card, CardContent, CardHeader, CardTitle } from '../ui/card';
import { Badge } from '../ui/badge';

interface Dimension {
  dimension: string;
  score: number;
  status: 'green' | 'yellow' | 'red';
  confidence: string;
  message: string;
}

interface HealthGridProps {
  dimensions: Dimension[];
}

const statusColors = {
  green: 'bg-green-500',
  yellow: 'bg-yellow-500',
  red: 'bg-red-500',
};

const dimensionLabels: Record<string, string> = {
  liquidity: 'Liquidity',
  cashflow: 'Cashflow',
  debt: 'Debt',
  concentration: 'Concentration',
  staleness: 'Freshness',
  action: 'Action',
};

export function HealthGrid({ dimensions }: HealthGridProps) {
  return (
    <div className="grid grid-cols-2 md:grid-cols-3 gap-4">
      {dimensions.map((dim) => (
        <Card key={dim.dimension}>
          <CardHeader className="pb-2">
            <CardTitle className="text-sm font-medium">
              {dimensionLabels[dim.dimension] || dim.dimension}
            </CardTitle>
          </CardHeader>
          <CardContent>
            <div className="flex items-center justify-between">
              <div className="text-2xl font-bold">{dim.score}</div>
              <div className={`w-3 h-3 rounded-full ${statusColors[dim.status]}`} />
            </div>
            <p className="text-xs text-muted-foreground mt-2">{dim.message}</p>
          </CardContent>
        </Card>
      ))}
    </div>
  );
}
```

- [ ] **Step 3: Update Dashboard to include HealthGrid**

```tsx
// web/src/pages/Dashboard.tsx - add import and usage
import { HealthGrid } from '../components/dashboard/HealthGrid';
import { useHealth } from '../hooks/useHealth';

// In the component:
const { data: healthData } = useHealth();

// In the JSX:
{healthData?.dimensions && (
  <HealthGrid dimensions={healthData.dimensions} />
)}
```

- [ ] **Step 4: Commit**

```bash
git add web/src/
git commit -m "feat: create HealthGrid component"
```

