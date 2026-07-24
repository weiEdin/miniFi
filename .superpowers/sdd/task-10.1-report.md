# Task 10.1: Create ReportList component

## Status: DONE

## What was implemented
- `web/src/hooks/useReports.ts` — React Query hook that calls `api.reports.list()` with typed `Report[]` return
- `web/src/components/reports/ReportList.tsx` — Renders a list of report cards with name, status badge, last generated date, and View/Generate/Export PDF buttons

## Files changed
- Created: `web/src/hooks/useReports.ts`
- Created: `web/src/components/reports/ReportList.tsx`

## Type exports
- `Report` interface exported from `useReports.ts` and imported in `ReportList.tsx`

## Build & Lint
- TypeScript: `tsc --noEmit` passes with 0 errors
- Lint: `oxlint` passes with 0 errors (3 pre-existing warnings in unrelated UI files)

## Self-review findings
- Used typed `useQuery<Report[]>` following existing `useDashboard` pattern
- Exported `Report` interface from hook to avoid duplication in component
- Component matches task spec exactly with existing codebase conventions
