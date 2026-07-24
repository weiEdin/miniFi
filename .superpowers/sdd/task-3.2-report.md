## Task 3.2: Create rule instances API endpoints

**Status:** DONE

### What I implemented
- `src/api/routes/rule_instances.py` — 4 endpoints for rule instance CRUD
- `src/api/app.py` — registered the new router
- `tests/api/test_rule_instances.py` — 5 tests

### Endpoints
| Method | Path | Description |
|--------|------|-------------|
| GET | `/api/rule-instances` | List all rule instances (optional `?account_id=` filter) |
| POST | `/api/rule-instances` | Create a rule instance (JSON body: `account_id`, `rule_id`, `value`) |
| PUT | `/api/rule-instances/{instance_id}` | Update a rule instance |
| DELETE | `/api/rule-instances/{instance_id}` | Delete a rule instance |

### TDD Evidence
**RED:** `pytest tests/api/test_rule_instances.py -v` — 5 failed with 404 Not Found (expected)
**GREEN:** `pytest tests/api/test_rule_instances.py -v` — 5 passed after implementation

### Test Results
Full suite: **352/352 passing**, output pristine (only pre-existing deprecation warnings)

### Files Changed
- `src/api/routes/rule_instances.py` (created)
- `src/api/app.py` (modified — added router import + include)
- `tests/api/test_rule_instances.py` (created)

### Implementation Notes
- **GET** reads from the Pydantic `AccountsConfig` model, iterating `alerts.balance_below`, `alerts.balance_critical`, `alerts.buffer_months`, and `staleness_days`
- **POST/PUT** use a Pydantic `RuleInstanceRequest` model for input validation (returns 422 on missing fields)
- **DELETE** parses `{account_id}_{rule_id}` via `rsplit("_", 1)`
- I used `HTTPException` instead of the tuple `(dict, status_code)` return pattern because that pattern doesn't work with this FastAPI version (the same issue exists in `rule_types.py` — a pre-existing concern)

### Self-Review Findings
- The brief's GET implementation assumed `account.rules.alerts.balance_below` structure. The actual `accounts.yaml` uses this nested structure, so it works correctly for existing data
- **Concern:** `WriteLayer.write_rule_instance()` stores flat keys (`account["rules"][rule_id] = value`), but `load_accounts_config()` returns a nested Pydantic model. Rules written via POST will be stored flat in YAML but won't be read back by GET (Pydantic ignores extra fields). This is a pre-existing architectural mismatch between the WriteLayer and the schema — not introduced by this task, but worth noting
