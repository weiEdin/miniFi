# Task 7.2: Create Assets page with tabs

## What I implemented

Created the Assets page with tab-based filtering for accounts by domain, plus the corresponding route.

### Files created/modified:
- **`web/src/pages/Assets.tsx`** (new): Assets page with 4 tabs (Cash, Investment, Property, Liability) that filter accounts by domain. Cash shows UK_OPERATIONS + CHINA_LIVING, Investment shows UK_INVESTMENTS + GLOBAL_SAVINGS, Property shows UK_INVESTMENTS, Liability filters by asset_type.
- **`web/src/App.tsx`** (modified): Added BrowserRouter with routes for Dashboard (/) and Assets (/assets). Replaced Vite boilerplate.
- **`web/src/hooks/useAssets.ts`** (modified): Added `AssetsData` interface for proper TypeScript typing of the API response.
- **`web/src/pages/Dashboard.tsx`** (modified): Fixed to work with typed useAssets response (accessing `assetsData.accounts` instead of treating it as an array).

## What I tested

- **TypeScript compilation**: `npx tsc --noEmit` — passes with no errors
- **Build**: `npm run build` — succeeds cleanly
- **Lint**: `npm run lint` — 0 errors (3 pre-existing warnings in other files)
- **Backend tests**: `pytest tests/test_assets_api.py` — 6/6 passing

## Self-review findings

- The task brief's code was followed exactly for Assets.tsx
- Added proper TypeScript interface for useAssets hook (matching the pattern used by useDashboard) to fix build errors
- Fixed a pre-existing bug in Dashboard.tsx where `assetsData` was treated as an array but the API returns `{ accounts: [...] }`
- All existing functionality preserved

## Files changed

| File | Change |
|------|--------|
| `web/src/pages/Assets.tsx` | New file — Assets page with tabs |
| `web/src/App.tsx` | Added routes |
| `web/src/hooks/useAssets.ts` | Added AssetsData interface |
| `web/src/pages/Dashboard.tsx` | Fixed assetsData usage |
