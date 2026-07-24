### Task 10.2: Create Reports page

**Files:**
- Create: `web/src/pages/Reports.tsx`
- Modify: `web/src/App.tsx` (add route)

**Interfaces:**
- Consumes: `useReports()`
- Produces: Reports page

- [ ] **Step 1: Create Reports page**

```tsx
// web/src/pages/Reports.tsx
import { useReports } from '../hooks/useReports';
import { ReportList } from '../components/reports/ReportList';
import { Skeleton } from '../components/ui/skeleton';

export function Reports() {
  const { data, isLoading } = useReports();

  if (isLoading) {
    return <Skeleton className="h-64" />;
  }

  return (
    <div className="space-y-6">
      <h1 className="text-2xl font-bold">Reports</h1>
      <ReportList
        reports={data?.reports || []}
        onGenerate={(id) => console.log('Generate', id)}
        onView={(id) => console.log('View', id)}
        onExport={(id) => console.log('Export', id)}
      />
    </div>
  );
}
```

- [ ] **Step 2: Update App.tsx with route**

```tsx
// web/src/App.tsx - add route
import { Reports } from './pages/Reports';

// In Routes:
<Route path="/reports" element={<Reports />} />
```

- [ ] **Step 3: Commit**

```bash
git add web/src/
git commit -m "feat: create Reports page"
```

