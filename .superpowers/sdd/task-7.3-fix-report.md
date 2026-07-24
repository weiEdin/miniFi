# Task 7.3 Fix Report

## What Was Fixed

### 1. Missing Component File
Created `web/src/components/assets/AccountDetail.tsx` with three reusable components extracted from the page:
- `AccountInfoCard` — displays balance, currency, domain, and asset count
- `AssetListCard` — renders the list of assets with name, type, value, and date
- `BalanceTrendCard` — renders the 30-day balance trend line chart

Follows the existing pattern (`AccountCard.tsx`, `AccountList.tsx`): interfaces defined inline, components exported individually.

### 2. Dead "+ Add Asset" Button Removed
Removed the non-functional button at line 91 of the original page (`<Button variant="outline" className="w-full">+ Add Asset</Button>`) since it had no `onClick` handler and was not in the brief requirements.

### 3. `any` Casts Replaced With Proper Types
- Added typed interfaces (`AccountData`, `AssetData`, `AccountAssetsData`, `SnapshotData`, `AccountSnapshotsData`) to `web/src/hooks/useAccount.ts`
- Added type parameters to all three `useQuery` calls
- Added explicit `as Promise<T>` casts in query functions (matching the pattern in `useDashboard.ts`)
- Replaced `(a: any)` and `(asset: any)` in the component with proper `Asset` type usage

## Build Results

- `tsc -b`: ✅ passes
- `vite build`: ✅ passes (680 kB JS bundle, warning about chunk size is pre-existing)

## Files Changed

| File | Change |
|------|--------|
| `web/src/components/assets/AccountDetail.tsx` | **Created** — reusable components |
| `web/src/pages/AccountDetail.tsx` | Simplified to compose extracted components, removed dead button |
| `web/src/hooks/useAccount.ts` | Added typed interfaces and type parameters for `useQuery` |
