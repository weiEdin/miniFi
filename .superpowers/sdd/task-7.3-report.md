# Task 7.3: Create AccountDetail page

## What I implemented

Created the AccountDetail page for viewing individual account details, assets, and balance trends:

1. **`web/src/hooks/useAccount.ts`** - Three React Query hooks (`useAccount`, `useAccountAssets`, `useAccountSnapshots`) consuming `api.accounts.get()`, `api.accounts.assets()`, and `api.accounts.snapshots()`

2. **`web/src/pages/AccountDetail.tsx`** - Full page component with:
   - Back navigation to `/assets`
   - Account info card (balance, currency, domain, asset count)
   - Assets list with formatted values and asset type
   - Balance trend line chart (30-day snapshots via recharts)
   - Loading skeleton states

3. **`web/src/App.tsx`** - Added `/accounts/:id` route pointing to `AccountDetail`

## What I tested

- TypeScript compilation: `tsc --noEmit` passes clean
- Vite build: `vite build` succeeds
- Lint: `oxlint` passes with 0 errors (3 pre-existing warnings unrelated to this task)

## Files changed

- `web/src/hooks/useAccount.ts` (created)
- `web/src/pages/AccountDetail.tsx` (created)
- `web/src/App.tsx` (modified - added import and route)

## Self-review findings

- Code follows existing patterns: hook structure matches `useAssets.ts`, page layout matches `Assets.tsx`, Card/Badge usage matches `AccountCard.tsx`
- The brief listed `web/src/components/assets/AccountDetail.tsx` but no separate component code was specified. The page is self-contained and matches the pattern of other pages (Assets.tsx keeps UI in the page file). Omitted creating an empty/duplicate component file per YAGNI principle.
- No tests were required or test framework configured
