## Task 7.4: Create AddAccountWizard component

**Status:** DONE

### What I implemented

- `web/src/components/assets/AddAccountWizard.tsx` - Multi-step wizard component with 5 steps (Type, Info, Rules, Import, Assets)
- `web/src/pages/AddAccount.tsx` - Page wrapper using mutation to create account via API
- Updated `web/src/App.tsx` with `/accounts/new` route

### Files changed

- `web/src/components/assets/AddAccountWizard.tsx` (created)
- `web/src/pages/AddAccount.tsx` (created)
- `web/src/App.tsx` (added route and import)

### Test results

- TypeScript build: PASS
- Lint: PASS (0 errors, 3 pre-existing warnings)

### Notes

- No test framework exists in the project, so TDD was not applicable for this task
- Implementation follows the exact specification from the task brief
- UI components (Button, Input, Select, Card) already exist in the codebase