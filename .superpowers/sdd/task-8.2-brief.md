### Task 8.2: Create RuleInstanceList component

**Files:**
- Create: `web/src/components/rules/RuleInstanceList.tsx`
- Create: `web/src/hooks/useRuleInstances.ts`

**Interfaces:**
- Consumes: `api.ruleInstances.list()`
- Produces: RuleInstanceList component

- [ ] **Step 1: Create useRuleInstances hook**

```typescript
// web/src/hooks/useRuleInstances.ts
import { useQuery } from '@tanstack/react-query';
import { api } from '../lib/api';

export function useRuleInstances(accountId?: string) {
  return useQuery({
    queryKey: ['rule-instances', accountId],
    queryFn: () => api.ruleInstances.list(accountId),
  });
}
```

- [ ] **Step 2: Create RuleInstanceList component**

```tsx
// web/src/components/rules/RuleInstanceList.tsx
import { Card, CardContent, CardHeader, CardTitle } from '../ui/card';
import { Button } from '../ui/button';

interface RuleInstance {
  id: string;
  account_id: string;
  rule_id: string;
  value: number;
}

interface RuleInstanceListProps {
  instances: RuleInstance[];
  onEdit: (instance: RuleInstance) => void;
  onDelete: (instanceId: string) => void;
  onAdd: () => void;
}

export function RuleInstanceList({ instances, onEdit, onDelete, onAdd }: RuleInstanceListProps) {
  // Group instances by account
  const grouped = instances.reduce((acc, instance) => {
    if (!acc[instance.account_id]) {
      acc[instance.account_id] = [];
    }
    acc[instance.account_id].push(instance);
    return acc;
  }, {} as Record<string, RuleInstance[]>);

  return (
    <Card>
      <CardHeader className="flex flex-row items-center justify-between">
        <CardTitle>Rule Instances</CardTitle>
        <Button size="sm" onClick={onAdd}>+ Add Instance</Button>
      </CardHeader>
      <CardContent>
        <div className="space-y-6">
          {Object.entries(grouped).map(([accountId, instances]) => (
            <div key={accountId}>
              <h3 className="font-medium mb-2">{accountId}</h3>
              <div className="space-y-2">
                {instances.map((instance) => (
                  <div key={instance.id} className="flex items-center justify-between p-3 border rounded-lg">
                    <div>
                      <div className="font-medium">{instance.rule_id}</div>
                      <div className="text-sm text-muted-foreground">Value: {instance.value}</div>
                    </div>
                    <div className="flex gap-2">
                      <Button variant="ghost" size="sm" onClick={() => onEdit(instance)}>Edit</Button>
                      <Button variant="ghost" size="sm" onClick={() => onDelete(instance.id)}>Delete</Button>
                    </div>
                  </div>
                ))}
              </div>
            </div>
          ))}
        </div>
      </CardContent>
    </Card>
  );
}
```

- [ ] **Step 3: Commit**

```bash
git add web/src/
git commit -m "feat: create RuleInstanceList component"
```

