# Backfill CLI Commands Implementation Plan

> **For agentic workers:** REQUIRED SUB-SKILL: Use superpowers:subagent-driven-development (recommended) or superpowers:executing-plans to implement this plan task-by-task. Steps use checkbox (`- [ ]`) syntax for tracking.

**Goal:** Add `minifi import` and `minifi trend` CLI commands for Phase 6 historical data backfill.

**Architecture:** Click CLI commands wrapping existing `BatchImportRunner`, `NetWorthCurves`, and `TrendAnalyzer` classes. Commands query the DB for snapshots, compute results, and output human-readable text.

**Tech Stack:** Python 3.11+, Click, SQLAlchemy, pytest

## Global Constraints

- Python >= 3.11
- Click >= 8.0
- SQLAlchemy >= 2.0
- Follow existing CLI patterns (see `src/cli/report.py`, `src/cli/cushion.py`)
- Tests use in-memory SQLite via `init_db(":memory:")` / `reset_db()`

---

### Task 1: Create `src/cli/backfill.py`

**Files:**
- Create: `src/cli/backfill.py`
- Test: `tests/unit/test_backfill_cli.py`

**Interfaces:**
- Consumes: `BatchImportRunner` (from `src.core.backfill.batch_import`), `NetWorthCurves` (from `src.core.backfill.curves`), `TrendAnalyzer` (from `src.core.backfill.trends`), `AssetSnapshot` (from `src.core.models`), `get_session` (from `src.core.db`)
- Produces: `import_command` (Click command), `trend_command` (Click command)

- [ ] **Step 1: Create `src/cli/backfill.py` with both commands**

```python
import click

from src.core.backfill.batch_import import BatchImportRunner
from src.core.backfill.curves import NetWorthCurves
from src.core.backfill.trends import TrendAnalyzer
from src.core.db import get_session
from src.core.models import AssetSnapshot


@click.command("import")
@click.option("--dir", "directory", required=True, type=click.Path(exists=True), help="Directory of statement files")
def import_command(directory):
    """Batch import historical statements."""
    runner = BatchImportRunner()
    result = runner.import_directory(__import__("pathlib").Path(directory))

    click.echo(f"Import complete: {result.files_processed} files processed")
    click.echo(f"  Imported: {result.files_imported}")
    click.echo(f"  Skipped:  {result.files_skipped}")
    click.echo(f"  Errors:   {result.files_error}")
    if result.files_imported > 0:
        click.echo(f"  Records:  {result.total_records}")


@click.command("trend")
@click.option("--start", required=True, help="Start date (YYYY-MM-DD)")
@click.option("--end", required=True, help="End date (YYYY-MM-DD)")
def trend_command(start, end):
    """Show net worth trend over a date range."""
    with get_session() as session:
        snapshots = (
            session.query(AssetSnapshot)
            .filter(AssetSnapshot.date >= start)
            .filter(AssetSnapshot.date <= end)
            .order_by(AssetSnapshot.date)
            .all()
        )

    if not snapshots:
        click.echo("No snapshots found in the specified date range.")
        return

    curves = NetWorthCurves()
    daily = curves.generate(snapshots)
    monthly = curves.monthly_points(daily)

    analyzer = TrendAnalyzer()
    analysis = analyzer.analyze(monthly)

    click.echo(f"Net Worth Trend: {analysis['period']}")
    click.echo(f"  Start: ¥{analysis['start_value']:,.2f}")
    click.echo(f"  End:   ¥{analysis['end_value']:,.2f}")
    click.echo(f"  Change: {analysis['change_pct']}%")
    if analysis["max_drawdown"] > 0:
        click.echo(f"  Max Drawdown: {analysis['max_drawdown']}%")
    for m in analysis["milestones"]:
        click.echo(
            f"  Milestone: {m['direction']} ¥{m['threshold']:,.0f} "
            f"on {m['date']}"
        )
```

- [ ] **Step 2: Create `tests/unit/test_backfill_cli.py`**

```python
from pathlib import Path
from click.testing import CliRunner

from src.cli.main import cli
from src.core.db import get_session, init_db, reset_db
from src.core.models import Asset, AssetSnapshot


def _seed_snapshots():
    with get_session() as session:
        asset = Asset(
            id="asset_trend_1",
            account_id="acct_trend_1",
            asset_type="cash",
            name="Test Savings",
            currency="CNY",
            market_value=500000.0,
        )
        session.add(asset)
        for date, value in [
            ("2024-01-01T00:00:00Z", 100000.0),
            ("2024-06-01T00:00:00Z", 500000.0),
        ]:
            snap = AssetSnapshot(
                id=f"snap_{date[:10]}",
                asset_id="asset_trend_1",
                date=date,
                market_value=value,
                currency="CNY",
            )
            session.add(snap)


def test_import_command_shows_output(tmp_path):
    init_db(":memory:")
    runner = CliRunner()
    result = runner.invoke(cli, ["import", "--dir", str(tmp_path)])
    assert result.exit_code == 0
    assert "Import complete" in result.output
    reset_db()


def test_trend_command_shows_output():
    init_db(":memory:")
    _seed_snapshots()
    runner = CliRunner()
    result = runner.invoke(cli, ["trend", "--start", "2024-01-01", "--end", "2024-12-31"])
    assert result.exit_code == 0
    assert "Net Worth Trend" in result.output
    assert "Change" in result.output
    reset_db()
```

- [ ] **Step 3: Register commands in `src/cli/main.py`**

Add import and `cli.add_command()` calls to `src/cli/main.py`:

```python
from src.cli.backfill import import_command, trend_command
```

And at bottom:

```python
cli.add_command(import_command)
cli.add_command(trend_command)
```

- [ ] **Step 4: Run tests**

```bash
cd /Users/wei/aiproject/opencode/miniFi && python3 -m pytest tests/unit/test_backfill_cli.py -v
```

Expected: 2 PASS

- [ ] **Step 5: Run full test suite**

```bash
python3 -m pytest --tb=short -q
```

Expected: all tests pass

- [ ] **Step 6: Run ruff**

```bash
python3 -m ruff check src/
```

Expected: no errors

- [ ] **Step 7: Commit**

```bash
git add src/cli/backfill.py src/cli/main.py tests/unit/test_backfill_cli.py
git commit -m "feat: add import and trend CLI commands for backfill"
```

### Task 2: Write Report

**Files:**
- Create: `.superpowers/sdd/phase6-task4-report.md`

- [ ] **Step 1: Write report file** with status, commits, test summary.
