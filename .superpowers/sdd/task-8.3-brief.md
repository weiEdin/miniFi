
**Files:**
- Create: `web/src/pages/Rules.tsx`
- Modify: `web/src/App.tsx` (add route)

**Interfaces:**
- Consumes: `useRuleTypes()`, `useRuleInstances()`
- Produces: Rules page

- [ ] **Step 1: Create Rules page**

```tsx
// web/src/pages/Rules.tsx
import { useState } from 'react';
import { useRuleTypes } from '../hooks/useRuleTypes';
import { useRuleInstances } from '../hooks/useRuleInstances';
import { RuleTypeList } from '../components/rules/RuleTypeList';
import { RuleInstanceList } from '../components/rules/RuleInstanceList';
import { Skeleton } from '../components/ui/skeleton';

export function Rules() {
  const { data: ruleTypesData, isLoading: typesLoading } = useRuleTypes();
  const { data: instancesData, isLoading: instancesLoading } = useRuleInstances();

  if (typesLoading || instancesLoading) {
    return (
      <div className="space-y-6">
        <Skeleton className="h-64" />
        <Skeleton className="h-64" />
      </div>
    );
  }

  return (
    <div className="space-y-6">
      <h1 className="text-2xl font-bold">Rules Management</h1>
      
      <RuleTypeList
        ruleTypes={ruleTypesData?.rule_types || []}
        onEdit={(rule) => console.log('Edit', rule)}
        onDelete={(id) => console.log('Delete', id)}
        onAdd={() => console.log('Add')}
      />
      
      <RuleInstanceList
        instances={instancesData?.rule_instances || []}
        onEdit={(instance) => console.log('Edit', instance)}
        onDelete={(id) => console.log('Delete', id)}
        onAdd={() => console.log('Add')}
      />
    </div>
  );
}
```

- [ ] **Step 2: Update App.tsx with route**

```tsx
// web/src/App.tsx - add route
import { Rules } from './pages/Rules';

// In Routes:
<Route path="/rules" element={<Rules />} />
```

- [ ] **Step 3: Commit**

```bash
git add web/src/
git commit -m "feat: create Rules page"
```

---

