### Task 6.3: Create AssetPieChart component

**Files:**
- Create: `web/src/components/dashboard/AssetPieChart.tsx`
- Create: `web/src/hooks/useAssets.ts`

**Interfaces:**
- Consumes: `api.assets.list()`, Recharts
- Produces: AssetPieChart component

- [ ] **Step 1: Create useAssets hook**

```typescript
// web/src/hooks/useAssets.ts
import { useQuery } from '@tanstack/react-query';
import { api } from '../lib/api';

export function useAssets() {
  return useQuery({
    queryKey: ['assets'],
    queryFn: () => api.assets.list(),
  });
}
```

- [ ] **Step 2: Create AssetPieChart component**

```tsx
// web/src/components/dashboard/AssetPieChart.tsx
import { PieChart, Pie, Cell, ResponsiveContainer, Legend, Tooltip } from 'recharts';
import { Card, CardContent, CardHeader, CardTitle } from '../ui/card';

interface AssetPieChartProps {
  assets: Array<{
    name: string;
    market_value: number;
  }>;
}

const COLORS = ['#6366F1', '#22C55E', '#F59E0B', '#EF4444', '#8B5CF6', '#EC4899'];

export function AssetPieChart({ assets }: AssetPieChartProps) {
  const data = assets.map((asset) => ({
    name: asset.name,
    value: asset.market_value,
  }));

  return (
    <Card>
      <CardHeader>
        <CardTitle className="text-sm font-medium text-muted-foreground">
          Asset Distribution
        </CardTitle>
      </CardHeader>
      <CardContent>
        <ResponsiveContainer width="100%" height={300}>
          <PieChart>
            <Pie
              data={data}
              cx="50%"
              cy="50%"
              labelLine={false}
              outerRadius={80}
              fill="#8884d8"
              dataKey="value"
            >
              {data.map((_, index) => (
                <Cell key={`cell-${index}`} fill={COLORS[index % COLORS.length]} />
              ))}
            </Pie>
            <Tooltip />
            <Legend />
          </PieChart>
        </ResponsiveContainer>
      </CardContent>
    </Card>
  );
}
```

- [ ] **Step 3: Update Dashboard to include AssetPieChart**

```tsx
// web/src/pages/Dashboard.tsx - add import and usage
import { AssetPieChart } from '../components/dashboard/AssetPieChart';
import { useAssets } from '../hooks/useAssets';

// In the component:
const { data: assetsData } = useAssets();

// Flatten assets for pie chart
const allAssets = assetsData?.accounts?.flatMap((account: any) => 
  account.assets?.map((asset: any) => ({
    name: asset.name,
    market_value: asset.market_value,
  })) || []
) || [];

// In the JSX:
<AssetPieChart assets={allAssets} />
```

- [ ] **Step 4: Commit**

```bash
git add web/src/
git commit -m "feat: create AssetPieChart component"
```

---

## Phase 7: Asset Management + Account Detail

