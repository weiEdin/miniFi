# Task Review: 7.4

**Reviewer:** subagent
**Date:** 2026-07-15

## Verdict

**Spec:** APPROVED — implementation matches brief exactly
**Quality:** NEEDS_FIXES — `any` cast in mutationFn should use `WizardData` type

## Spec Compliance

### Missing
None. All brief requirements are met:
- `AddAccountWizard.tsx` created with 5-step wizard, `WizardData` interface, correct imports from `../ui/`
- `AddAccount.tsx` created with `useMutation`, `useQueryClient`, `useNavigate`, and `api.accounts.create()`
- `App.tsx` updated with `/accounts/new` route and `AddAccount` import
- Steps 2 (Rules), 3 (Import), 4 (Assets) are empty placeholders — correct per plan

### Extra (not in brief)
None. Implementation is a faithful reproduction of the brief's code.

### Incorrect
None.

## Code Quality

### Issues (Important)
- **`any` type in mutationFn** — `AddAccount.tsx:11`: `mutationFn: (data: any) => api.accounts.create(data)` should be `(data: WizardData)` to maintain TypeScript strict mode correctness. The `WizardData` type is already defined in `AddAccountWizard.tsx` and should be imported or the interface duplicated. (Note: the brief itself specifies `any` here, so this is spec-compliant but poor practice for a strict TS project. The upstream `api.accounts.create` also uses `any`, so this is a systemic issue — ⚠️ outside scope of this task.)

### Issues (Minor)
- **No form validation** — the wizard allows advancing to "Create Account" with empty name/institution fields. No required-field checks exist. This is consistent with the brief, but worth noting for Phase 8+ when steps get real content.
- **Account types shown as raw strings** — step 0 displays `credit_card`, `other`, etc. without human-friendly labels. Brief specifies this, but UX improvement deferred to later phases.

### Strengths
- Clean component separation: wizard component is stateless (callback-driven), page handles mutation/navigation
- Correct use of TanStack Query (`useMutation` + `invalidateQueries` + `navigate`)
- Proper use of shadcn/ui primitives (Card, Button, Input, Select)
- Placeholder steps correctly scaffolded for future phases
- TypeScript compiles cleanly (0 errors)

## Files Modified (this task only)

| File | Change |
|------|--------|
| `web/src/components/assets/AddAccountWizard.tsx` | Created (136 lines) |
| `web/src/pages/AddAccount.tsx` | Created (23 lines) |
| `web/src/App.tsx` | Added route + import (2 lines) |

## Test Assessment

No tests present. The project has no test framework installed (no vitest, jest, or test script in `package.json`). The task report accurately notes this. No action required for this task — test infrastructure is outside scope.

## Recommendation

Proceed — the implementation is a byte-identical reproduction of the task brief. The `any` type issue in `AddAccount.tsx:11` is inherited from the brief's own code and the upstream `api.ts` client (both pre-existing), so it does not block this task. Flag for follow-up when the API layer gets proper typing.
