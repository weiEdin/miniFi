# Task 6.2: Create HealthGrid component

## What I Implemented

1. **`web/src/hooks/useHealth.ts`** — React Query hook that fetches health data from `/api/health`. Exports `HealthDimension` interface and `useHealth` hook with typed response (`HealthData`).

2. **`web/src/components/dashboard/HealthGrid.tsx`** — Grid component displaying 6 health dimensions (liquidity, cashflow, debt, concentration, staleness, action) as cards with score, status indicator dot, and message.

3. **`web/src/pages/Dashboard.tsx`** — Updated to import and render `HealthGrid` using `useHealth()` hook, displaying dimensions below the existing summary cards.

## Tests

- **TypeScript**: `tsc --noEmit` — passes cleanly, no errors
- **Lint**: `oxlint` — 0 errors (3 pre-existing warnings in ui/ components)
- **Backend tests**: 378 passed, 0 failed (pre-existing environment issue with `python-multipart` resolved)

No frontend tests exist for these components (no test framework configured in web/).

## Files Changed

- `web/src/hooks/useHealth.ts` (new)
- `web/src/components/dashboard/HealthGrid.tsx` (new)
- `web/src/pages/Dashboard.tsx` (modified — added imports and HealthGrid rendering)

## Self-Review

- Follows existing patterns from `useDashboard.ts` hook and `NetWorthCard.tsx` component
- Reuses existing UI primitives (`Card`, `CardContent`, `CardHeader`, `CardTitle`)
- `HealthDimension` interface exported from hook and imported by component (avoids duplication)
- `statusColors` uses Tailwind classes matching the backend's green/yellow/red status values
- Gracefully handles missing health data with optional chaining (`healthData?.dimensions`)
