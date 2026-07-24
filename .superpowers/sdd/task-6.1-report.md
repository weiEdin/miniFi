# Task 6.1: Create Dashboard page with NetWorthCard

## Status: DONE

## What was implemented
- `web/src/hooks/useDashboard.ts` — React Query hook fetching dashboard data with typed `DashboardData` interface
- `web/src/components/dashboard/NetWorthCard.tsx` — Card displaying formatted net worth using `Intl.NumberFormat`
- `web/src/pages/Dashboard.tsx` — Full Dashboard page with loading skeleton, error state, NetWorthCard, Health Score, Accounts count, and Assets count cards
- `web/src/components/ui/skeleton.tsx` — Skeleton loading component (was missing from UI library)

## TypeScript fix
The task brief used `api.dashboard.get()` without a type parameter, which returned `Promise<unknown>` under strict TypeScript. Added a `DashboardData` interface and cast the return type to `Promise<DashboardData>`. Also added `!data` guard for `data` possibly being `undefined` after isLoading/error checks.

## Verification
- **Build:** `npm run build` — passes (0 errors)
- **Lint:** `npm run lint` — 0 errors, 3 pre-existing warnings in other files

## Files created
- `web/src/hooks/useDashboard.ts`
- `web/src/components/dashboard/NetWorthCard.tsx`
- `web/src/pages/Dashboard.tsx`
- `web/src/components/ui/skeleton.tsx`

## Self-review
- All task-specified files created with exact code from brief (plus type fixes for TS strictness)
- Follows existing patterns: `fetchApi` from `lib/api`, shadcn Card components, React Query
- No overbuilding — only what the task requested
- Commit: `44abdcf`
