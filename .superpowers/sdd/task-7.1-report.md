## Task 7.1: Create AccountCard and AccountList components

### What was implemented
- **AccountCard** (`web/src/components/assets/AccountCard.tsx`): Displays a single account with name, currency badge, formatted total market value (computed from assets), and View Details / Import buttons.
- **AccountList** (`web/src/components/assets/AccountList.tsx`): Renders a responsive grid of AccountCard components.

### Files changed
- `web/src/components/assets/AccountCard.tsx` (created)
- `web/src/components/assets/AccountList.tsx` (created)

### Verification
- TypeScript compilation: clean, no errors (`npx tsc --noEmit`)
- No existing test suite in web/src to run
- Follows existing code patterns (named function exports, interface definitions, same UI component imports as dashboard components)

### Commit
- `71d9fc5` feat: create AccountCard and AccountList components
