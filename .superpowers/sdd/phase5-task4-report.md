# Phase 5 Task 4: Cushion CLI Commands

## Status: DONE

## Files Created/Modified

| File | Action |
|------|--------|
| `src/cli/cushion.py` | Created — `cushion` and `pipeline` Click commands |
| `src/cli/main.py` | Modified — registered both commands |
| `tests/unit/test_cushion_cli.py` | Created — 2 tests |

## Commands

### `minifi cushion`
- Loads rules from `config/rules.yaml` (raw dict for cushion module)
- Queries all CNY accounts, sums cash asset `market_value` as balances
- Uses `SafetyCushionCalculator.calculate_rmb()` with expenses from rules
- Outputs: total cash, monthly expenses, months covered, target, gap

### `minifi pipeline`
- Loads rules from `config/rules.yaml`
- Queries all GBP accounts + their latest `AssetSnapshot` data
- Passes account dicts and snapshots to `PaymentPipelineMonitor.check_pipeline()`
- Outputs: Barclays balance/headroom/status, Chase balance/can-top-up, alerts

## Tests

| Test | Result |
|------|--------|
| `test_cushion_command_shows_output` | PASSED |
| `test_pipeline_command_shows_output` | PASSED |

## Verification

- `pytest tests/unit/test_cushion_cli.py -v` — 2/2 passed
- `pytest --tb=short -q` — 145/145 passed
- `ruff check src/` — All checks passed

## Commit

`fcb1fe0` — feat(cli): add cushion and pipeline commands for safety cushion status
