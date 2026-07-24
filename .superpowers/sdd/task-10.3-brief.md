
**Files:**
- Create: `web/src/pages/Settings.tsx`
- Create: `web/src/components/settings/SettingsForm.tsx`
- Modify: `web/src/App.tsx` (add route)

**Interfaces:**
- Consumes: `api.rules.list()`, `api.rules.update()`
- Produces: Settings page

- [ ] **Step 1: Create SettingsForm component**

```tsx
// web/src/components/settings/SettingsForm.tsx
import { useState } from 'react';
import { Button } from '../ui/button';
import { Input } from '../ui/input';
import { Card, CardContent, CardHeader, CardTitle } from '../ui/card';

interface Rule {
  rule_id: string;
  value: number;
  unit: string;
  description: string;
}

interface SettingsFormProps {
  rules: Rule[];
  onSave: (ruleId: string, value: number) => void;
}

export function SettingsForm({ rules, onSave }: SettingsFormProps) {
  const [values, setValues] = useState<Record<string, number>>(
    rules.reduce((acc, rule) => ({ ...acc, [rule.rule_id]: rule.value }), {})
  );

  return (
    <Card>
      <CardHeader>
        <CardTitle>Settings</CardTitle>
      </CardHeader>
      <CardContent className="space-y-4">
        {rules.map((rule) => (
          <div key={rule.rule_id} className="flex items-center justify-between">
            <div>
              <div className="font-medium">{rule.rule_id}</div>
              <div className="text-sm text-muted-foreground">{rule.description}</div>
            </div>
            <div className="flex items-center gap-2">
              <Input
                type="number"
                className="w-24"
                value={values[rule.rule_id] || rule.value}
                onChange={(e) => setValues({ ...values, [rule.rule_id]: parseFloat(e.target.value) })}
              />
              <span className="text-sm text-muted-foreground">{rule.unit}</span>
              <Button size="sm" onClick={() => onSave(rule.rule_id, values[rule.rule_id])}>
                Save
              </Button>
            </div>
          </div>
        ))}
      </CardContent>
    </Card>
  );
}
```

- [ ] **Step 2: Create Settings page**

```tsx
// web/src/pages/Settings.tsx
import { useQuery, useMutation, useQueryClient } from '@tanstack/react-query';
import { api } from '../lib/api';
import { SettingsForm } from '../components/settings/SettingsForm';
import { Skeleton } from '../components/ui/skeleton';

export function Settings() {
  const queryClient = useQueryClient();
  
  const { data, isLoading } = useQuery({
    queryKey: ['rules'],
    queryFn: () => api.rules.list(),
  });

  const mutation = useMutation({
    mutationFn: ({ ruleId, value }: { ruleId: string; value: number }) => 
      api.rules.update(ruleId, { value }),
    onSuccess: () => {
      queryClient.invalidateQueries({ queryKey: ['rules'] });
    },
  });

  if (isLoading) {
    return <Skeleton className="h-64" />;
  }

  return (
    <div className="space-y-6">
      <h1 className="text-2xl font-bold">Settings</h1>
      <SettingsForm
        rules={data?.rules || []}
        onSave={(ruleId, value) => mutation.mutate({ ruleId, value })}
      />
    </div>
  );
}
```

- [ ] **Step 3: Update App.tsx with route**

```tsx
// web/src/App.tsx - add route
import { Settings } from './pages/Settings';

// In Routes:
<Route path="/settings" element={<Settings />} />
```

- [ ] **Step 4: Commit**

```bash
git add web/src/
git commit -m "feat: create Settings page"
```

---

