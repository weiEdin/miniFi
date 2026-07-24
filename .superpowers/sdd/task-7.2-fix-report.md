# Task 7.2 Fix Report

## What Was Fixed

**Liability tab filter broken** in `web/src/pages/Assets.tsx:27-28`

### Issue
- `accounts.filter((a: any) => a.asset_type === 'liability')` was filtering accounts by `asset_type`, but `asset_type` is a property of assets within accounts, not of accounts themselves
- Result: Liability tab always showed empty list

### Solution
- Changed filter to check if account contains at least one liability asset: `a.assets?.some(asset => asset.asset_type === 'liability')`
- Removed unnecessary `any` casts - TypeScript now infers proper types from `AssetsData` interface

## Build/Test Results

Build passes successfully:
```
tsc -b && vite build
✓ built in 235ms
```

## Files Changed

- `web/src/pages/Assets.tsx` - Fixed liability filter logic, removed `any` casts
