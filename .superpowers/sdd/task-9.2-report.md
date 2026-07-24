# Task 9.2: Create ManualEntry component

## What I implemented
Created `web/src/components/import/ManualEntry.tsx` — a form component for manually entering asset data.

The component provides:
- Asset type selector (cash, stock, fund, bond, property, other)
- Asset name input
- Numeric value input
- Currency selector (GBP, USD, CNY) defaulting to account's currency
- Save button that calls `onSubmit` with validated data and resets fields

## What I tested
- TypeScript type-check passes (`tsc --noEmit`) with no errors
- No existing test infrastructure in `web/src/` to run tests against

## Files changed
- `web/src/components/import/ManualEntry.tsx` (created)

## Self-review findings
- Prefixed unused `accountId` prop with `_` to match `FileUpload.tsx` convention
- Component follows same patterns as FileUpload (Card-based layout, React state for form)
- All UI component APIs verified against actual implementations (Select, Button, Input, Card)
