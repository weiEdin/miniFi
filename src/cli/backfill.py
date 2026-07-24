from dataclasses import dataclass
from pathlib import Path

import click

from src.core.db import get_session

try:
    from src.core.models import AssetSnapshot, FxRate
except ImportError:
    # Refactored: AssetSnapshot removed. CLI will be rewritten.
    AssetSnapshot = None
    FxRate = None

try:
    from src.core.backfill.batch_import import BatchImportRunner
except ImportError:
    BatchImportRunner = None

try:
    from src.core.backfill.curves import NetWorthCurves
except ImportError:
    NetWorthCurves = None

try:
    from src.core.backfill.trends import TrendAnalyzer
except ImportError:
    TrendAnalyzer = None


@dataclass
class _Snap:
    date: str
    market_value: float | None
    currency: str


@click.command("import-batch")
@click.option("--dir", "directory", required=True, type=click.Path(exists=True, path_type=Path),
              help="Directory containing historical statement files.")
def batch_import(directory: Path):
    """Batch import historical statements from a directory."""
    if BatchImportRunner is None:
        raise NotImplementedError("Removed in data-model refactor — feature needs rewrite")
    runner = BatchImportRunner()
    result = runner.import_directory(directory)

    click.echo(f"Files processed: {result.files_processed}")
    click.echo(f"  Imported: {result.files_imported}")
    click.echo(f"  Skipped:  {result.files_skipped}")
    click.echo(f"  Errors:   {result.files_error}")
    click.echo(f"  Total records: {result.total_records}")

    for fr in result.results:
        status_icon = {"imported": "+", "skipped": "-", "error": "!"}.get(fr.status, "?")
        msg = f"  [{status_icon}] {fr.file_path}"
        if fr.error_message:
            msg += f" ({fr.error_message})"
        click.echo(msg)


@click.command("trend")
@click.option("--start", required=True, help="Start date (YYYY-MM-DD).")
@click.option("--end", required=True, help="End date (YYYY-MM-DD).")
def trend(start: str, end: str):
    """Show net worth trend between two dates."""
    if AssetSnapshot is None or FxRate is None or NetWorthCurves is None or TrendAnalyzer is None:
        raise NotImplementedError("Removed in data-model refactor — feature needs rewrite")
    with get_session() as session:
        rows = (
            session.query(AssetSnapshot)
            .filter(AssetSnapshot.date >= start, AssetSnapshot.date <= end)
            .order_by(AssetSnapshot.date)
            .all()
        )

        if not rows:
            click.echo(f"No snapshots found between {start} and {end}.")
            return

        snapshots = [
            _Snap(date=r.date, market_value=r.market_value, currency=r.currency)
            for r in rows
        ]

        # Build fx rate lookup
        fx_pairs = (
            session.query(FxRate)
            .filter(FxRate.date >= start, FxRate.date <= end)
            .all()
        )
        fx_rates = {(r.from_currency, r.to_currency): r.rate for r in fx_pairs}

    curves = NetWorthCurves()
    daily = curves.generate(snapshots, fx_rates=fx_rates)
    monthly = curves.monthly_points(daily)

    click.echo(f"Net worth trend: {start} to {end}")
    click.echo(f"  Daily data points: {len(daily)}")
    click.echo(f"  Monthly data points: {len(monthly)}")

    if monthly:
        analyzer = TrendAnalyzer()
        analysis = analyzer.analyze(monthly)
        click.echo(f"\nPeriod: {analysis['period']}")
        click.echo(f"Start:  {analysis['start_value']:>12,.2f} CNY")
        click.echo(f"End:    {analysis['end_value']:>12,.2f} CNY")
        click.echo(f"Change: {analysis['change_pct']:>+.2f}%")
        click.echo(f"Max drawdown: {analysis['max_drawdown']:.2f}%")

        if analysis["milestones"]:
            click.echo("\nMilestones:")
            for m in analysis["milestones"]:
                direction = "crossed above" if m["direction"] == "above" else "fell below"
                click.echo(
                    f"  {m['date']}: {direction} {m['threshold']:,.0f} CNY "
                    f"(actual: {m['value']:,.2f} CNY)"
                )
