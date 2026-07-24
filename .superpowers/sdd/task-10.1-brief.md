### Task 10.1: Create ReportList component

**Files:**
- Create: `web/src/components/reports/ReportList.tsx`
- Create: `web/src/hooks/useReports.ts`

**Interfaces:**
- Consumes: `api.reports.list()`
- Produces: ReportList component

- [ ] **Step 1: Create useReports hook**

```typescript
// web/src/hooks/useReports.ts
import { useQuery } from '@tanstack/react-query';
import { api } from '../lib/api';

export function useReports() {
  return useQuery({
    queryKey: ['reports'],
    queryFn: () => api.reports.list(),
  });
}
```

- [ ] **Step 2: Create ReportList component**

```tsx
// web/src/components/reports/ReportList.tsx
import { Card, CardContent, CardHeader, CardTitle } from '../ui/card';
import { Button } from '../ui/button';
import { Badge } from '../ui/badge';

interface Report {
  id: string;
  name: string;
  last_generated: string | null;
  status: string;
}

interface ReportListProps {
  reports: Report[];
  onGenerate: (id: string) => void;
  onView: (id: string) => void;
  onExport: (id: string) => void;
}

export function ReportList({ reports, onGenerate, onView, onExport }: ReportListProps) {
  return (
    <div className="space-y-4">
      {reports.map((report) => (
        <Card key={report.id}>
          <CardHeader className="flex flex-row items-center justify-between pb-2">
            <CardTitle className="text-lg">{report.name}</CardTitle>
            <Badge variant={report.status === 'ready' ? 'default' : 'secondary'}>
              {report.status}
            </Badge>
          </CardHeader>
          <CardContent>
            <div className="flex items-center justify-between">
              <div className="text-sm text-muted-foreground">
                Last generated: {report.last_generated || 'Never'}
              </div>
              <div className="flex gap-2">
                <Button variant="outline" size="sm" onClick={() => onView(report.id)}>View</Button>
                <Button variant="outline" size="sm" onClick={() => onGenerate(report.id)}>Generate</Button>
                <Button variant="outline" size="sm" onClick={() => onExport(report.id)}>Export PDF</Button>
              </div>
            </div>
          </CardContent>
        </Card>
      ))}
    </div>
  );
}
```

- [ ] **Step 3: Commit**

```bash
git add web/src/
git commit -m "feat: create ReportList component"
```

