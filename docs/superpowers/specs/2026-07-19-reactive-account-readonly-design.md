# Reactive Account (Read-Only) Design

## Overview

Add a `is_readonly` flag to accounts. When enabled, all mutations on the account and its positions/history are blocked with 403 Forbidden.

## Requirements

- Account can be marked as readonly
- When readonly, all account mutations are blocked (update, delete, activate/deactivate)
- When readonly, all position mutations are blocked (create, update, delete)
- When readonly, all position history mutations are blocked (add, delete)
- Frontend shows lock icon and disables edit/delete controls

## Database

### Migration

```sql
ALTER TABLE accounts ADD COLUMN is_readonly BOOLEAN DEFAULT 0;
```

### Model Change

Add to `Account` model in `src/core/models.py`:

```python
is_readonly = Column(Boolean, nullable=False, default=False)
```

## Backend API

### New Endpoint

```
PUT /api/accounts/{account_id}/readonly
```

Toggle `is_readonly` flag. Request body: `{ "is_readonly": true }`

### Modified Endpoints

All mutation endpoints check `account.is_readonly` before proceeding:

| Endpoint | Check |
|----------|-------|
| `PUT /api/accounts/{id}` | Account readonly → 403 |
| `DELETE /api/accounts/{id}` | Account readonly → 403 |
| `PUT /api/accounts/{id}/deactivate` | Account readonly → 403 |
| `PUT /api/accounts/{id}/activate` | Account readonly → 403 |
| `POST /api/positions` | Parent account readonly → 403 |
| `PUT /api/positions/{id}` | Parent account readonly → 403 |
| `DELETE /api/positions/{id}` | Parent account readonly → 403 |
| `POST /api/positions/{id}/history` | Parent account readonly → 403 |
| `DELETE /api/positions/{id}/history/{date}` | Parent account readonly → 403 |

### Error Response

```json
{
  "detail": "Account is read-only"
}
```

### Response Dict

Add `is_readonly` to `_account_to_dict()`:

```python
def _account_to_dict(account: Account) -> dict:
    return {
        ...
        "is_readonly": account.is_readonly,
    }
```

## Frontend

### TypeScript Types

Add to `AccountData` in `web/src/hooks/useAccounts.ts`:

```typescript
is_readonly: boolean;
```

### AccountDetail Page

- Show lock icon next to account name when `is_readonly`
- Disable edit/delete buttons when `is_readonly`
- Add "Toggle Read-Only" button in account actions

### PositionDetail Page

- Fetch parent account to check `is_readonly`
- Disable edit/delete controls when account is readonly

### AddAccountWizard

- Add optional "Read-Only" toggle in step 1 (account details)

## Testing

### Backend Tests

1. Test readonly account returns 403 on PUT
2. Test readonly account returns 403 on DELETE
3. Test readonly account returns 403 on position create
4. Test readonly account returns 403 on position update
5. Test readonly account returns 403 on position delete
6. Test readonly account returns 403 on history add
7. Test readonly toggle endpoint works
8. Test non-readonly account allows all operations

### Frontend Tests

- Verify lock icon displays when readonly
- Verify edit/delete buttons are disabled when readonly
