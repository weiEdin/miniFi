# Phase 4 Task 4: Report CLI Commands

**Status:** DONE

## What was built

Created `src/cli/report.py` with three CLI commands:

1. **`minifi report weekly`** — Generates weekly check report using `WeeklyCheckReport` and `AlertEngine`
   - `--output` option to save markdown to file
2. **`minifi report monthly`** — Generates monthly CFO report using `MonthlyCFOReport`
   - `--year` (required), `--month` (required), `--output` options
3. **`minifi alerts`** — Shows triggered alerts from `AlertEngine`
   - `--severity` filter (critical/warning/info)

## Key design decisions

- All DB queries run within `get_session()` context to avoid detached instance errors
- Alert rules are loaded from `config/rules.yaml` via `load_rules_config()`
- Report group uses `@click.group()` for subcommand routing; alerts is a standalone `@click.command()`
- Both registered in `src/cli/main.py`

## Test results

- 3 new tests in `tests/unit/test_report_cli.py` — all pass
- Full suite: 118/118 passed
- Ruff: clean

## Commit

`c147b2f` — feat: add report CLI commands for weekly, monthly, and alerts
