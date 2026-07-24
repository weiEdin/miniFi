# Task 10.2: Create Reports page

**Status:** DONE

## What I implemented

Created `web/src/pages/Reports.tsx` and added the `/reports` route to `web/src/App.tsx`.

The page:
- Uses `useReports()` hook to fetch report data
- Shows a loading skeleton while data loads
- Renders `ReportList` component with reports array
- Placeholder handlers for generate/view/export actions

## Files changed

- Created: `web/src/pages/Reports.tsx`
- Modified: `web/src/App.tsx` (added import + route)

## Verification

- `npx tsc --noEmit` — passes cleanly
- `npx vite build` — succeeds (chunk size warning is pre-existing, not from this change)
- Commit: `f54b753 feat: create Reports page`
