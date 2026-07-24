## Task 8.2: Create RuleInstanceList component

### What I implemented

Created two files:

1. **`web/src/hooks/useRuleInstances.ts`** - React Query hook that fetches rule instances from the API, with optional `accountId` filtering. Exports `RuleInstance` interface and `useRuleInstances` function.

2. **`web/src/components/rules/RuleInstanceList.tsx`** - Presentational component that displays rule instances grouped by account. Includes add, edit, and delete actions. Follows the same pattern as `RuleTypeList.tsx`.

### Files changed

- `web/src/hooks/useRuleInstances.ts` (created)
- `web/src/components/rules/RuleInstanceList.tsx` (created)

### Testing

- TypeScript compilation: clean (no errors)
- Lint (oxlint): 0 warnings, 0 errors

### Self-review

- Followed existing patterns from `useRuleTypes.ts` and `RuleTypeList.tsx`
- Exported `RuleInstance` interface from the hook for reuse
- Used typed query response matching backend shape (`{ rule_instances: RuleInstance[] }`)
- No tests (no test framework in project, not required by task)
