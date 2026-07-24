## Task 8.1: Create RuleTypeList component

### What I Implemented

1. **`web/src/hooks/useRuleTypes.ts`** - React Query hook that fetches rule types via `api.ruleTypes.list()`, returning typed data `{ rule_types: RuleType[] }`.

2. **`web/src/components/rules/RuleTypeList.tsx`** - Card-based list component displaying rule types with:
   - Header with "Rule Types" title and "+ Add Rule Type" button
   - Each rule shows: rule_id, description, badges (rule_type, unit, scope, related_analyzer), default value, Edit/Delete buttons
   - Props: `ruleTypes`, `onEdit`, `onDelete`, `onAdd`

### What I Tested

- `tsc --noEmit` - TypeScript type check passes (0 errors)
- `npm run lint` - ESLint passes (0 errors, 3 pre-existing warnings in ui/badge.tsx, ui/button.tsx, ui/form.tsx)
- `npm run build` - Production build succeeds

### TDD Evidence

TDD was not explicitly required for this task.

### Files Changed

- **Created:** `web/src/hooks/useRuleTypes.ts`
- **Created:** `web/src/components/rules/RuleTypeList.tsx`

### Self-Review Findings

1. **Type casting needed:** `fetchApi` returns `Promise<unknown>`, so `useRuleTypes` casts the result to `Promise<{ rule_types: RuleType[] }>` following the same pattern as `useAssets.ts`. This is a minor limitation of the shared `fetchApi` utility.

2. **Interface export:** The `RuleType` interface is exported from the hook file so `RuleTypeList.tsx` can import it. This follows DRY principles and keeps the type definition in one place.

### Commit

```
feat: create RuleTypeList component and useRuleTypes hook
```
