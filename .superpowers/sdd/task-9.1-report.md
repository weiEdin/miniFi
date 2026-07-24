# Task 9.1: Create FileUpload component

## Status: DONE

## Files Created
- `web/src/hooks/useImport.ts` - React Query mutation hook for file upload
- `web/src/components/import/FileUpload.tsx` - Drag & drop file upload component

## Implementation

Implemented exactly per spec with one minor adjustment:
- Prefixed `accountId` prop with underscore (`_accountId`) to suppress TypeScript unused variable error (the prop is part of the interface contract but not used directly in the component body)

## Verification

- `npm run build` (tsc + vite build): **PASS**
- `npm run lint` (oxlint): **PASS** (only pre-existing warnings from other files)

## Commits
- `879a07f` - feat: create FileUpload component and useImport hook
