### Task 8.1: Create RuleTypeList component

**Files:**
- Create: `web/src/components/rules/RuleTypeList.tsx`
- Create: `web/src/hooks/useRuleTypes.ts`

**Interfaces:**
- Consumes: `api.ruleTypes.list()`
- Produces: RuleTypeList component

- [ ] **Step 1: Create useRuleTypes hook**

```typescript
// web/src/hooks/useRuleTypes.ts
import { useQuery } from '@tanstack/react-query';
import { api } from '../lib/api';

export function useRuleTypes() {
  return useQuery({
    queryKey: ['rule-types'],
    queryFn: () => api.ruleTypes.list(),
  });
}
```

- [ ] **Step 2: Create RuleTypeList component**

```tsx
// web/src/components/rules/RuleTypeList.tsx
import { Card, CardContent, CardHeader, CardTitle } from '../ui/card';
import { Button } from '../ui/button';
import { Badge } from '../ui/badge';

interface RuleType {
  rule_id: string;
  rule_type: string;
  unit: string;
  default_value: number;
  scope: string;
  description: string;
  related_analyzer: string;
}

interface RuleTypeListProps {
  ruleTypes: RuleType[];
  onEdit: (rule: RuleType) => void;
  onDelete: (ruleId: string) => void;
  onAdd: () => void;
}

export function RuleTypeList({ ruleTypes, onEdit, onDelete, onAdd }: RuleTypeListProps) {
  return (
    <Card>
      <CardHeader className="flex flex-row items-center justify-between">
        <CardTitle>Rule Types</CardTitle>
        <Button size="sm" onClick={onAdd}>+ Add Rule Type</Button>
      </CardHeader>
      <CardContent>
        <div className="space-y-4">
          {ruleTypes.map((rule) => (
            <div key={rule.rule_id} className="flex items-center justify-between p-4 border rounded-lg">
              <div>
                <div className="font-medium">{rule.rule_id}</div>
                <div className="text-sm text-muted-foreground">{rule.description}</div>
                <div className="flex gap-2 mt-2">
                  <Badge variant="outline">{rule.rule_type}</Badge>
                  <Badge variant="outline">{rule.unit}</Badge>
                  <Badge variant="outline">{rule.scope}</Badge>
                  {rule.related_analyzer && (
                    <Badge variant="secondary">{rule.related_analyzer}</Badge>
                  )}
                </div>
              </div>
              <div className="flex items-center gap-2">
                <div className="text-right mr-4">
                  <div className="text-sm text-muted-foreground">Default</div>
                  <div className="font-medium">{rule.default_value}</div>
                </div>
                <Button variant="ghost" size="sm" onClick={() => onEdit(rule)}>Edit</Button>
                <Button variant="ghost" size="sm" onClick={() => onDelete(rule.rule_id)}>Delete</Button>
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
git commit -m "feat: create RuleTypeList component"
```

