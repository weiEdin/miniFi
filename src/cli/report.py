import click

from src.core.config import load_rules_config
from src.core.db import get_session

try:
    from src.core.models import Account, Asset, AssetSnapshot
except ImportError:
    # Refactored: Asset/AssetSnapshot removed. CLI will be rewritten.
    Account = None
    Asset = None
    AssetSnapshot = None

try:
    from src.reports.alerts import AlertEngine
    from src.reports.monthly_cfo import MonthlyCFOReport
    from src.reports.weekly_check import WeeklyCheckReport
except ImportError:
    AlertEngine = None
    MonthlyCFOReport = None
    WeeklyCheckReport = None


def _build_alert_rules() -> dict:
    rules_config = load_rules_config()
    alert_cfg = rules_config.alerts
    rules: dict = {}
    if alert_cfg.balance_below:
        rules["balance_below"] = alert_cfg.balance_below
        rules["default_balance_below"] = (
            min(alert_cfg.balance_below.values())
            if alert_cfg.balance_below
            else 0
        )
    if alert_cfg.stale_days:
        rules["stale_days"] = alert_cfg.stale_days
    rules["change_threshold_pct"] = alert_cfg.change_threshold_pct
    return rules


@click.group()
def report():
    """Generate financial reports."""


@report.command("weekly")
@click.option("--output", type=click.Path(), default=None, help="Save report to file")
def weekly_report(output):
    """Generate weekly check report."""
    if Account is None or AssetSnapshot is None or AlertEngine is None or WeeklyCheckReport is None:
        raise NotImplementedError("Removed in data-model refactor — feature needs rewrite")
    rules = _build_alert_rules()

    with get_session() as session:
        accounts = session.query(Account).all()
        snapshots = session.query(AssetSnapshot).all()

        engine = AlertEngine(rules)
        alerts = engine.check_all(accounts, snapshots)

        reporter = WeeklyCheckReport(rules)
        report_text = reporter.generate(accounts, snapshots, alerts)

    if output:
        with open(output, "w") as f:
            f.write(report_text)
        click.echo(f"✅ Report saved to {output}")
    else:
        click.echo(report_text)


@report.command("monthly")
@click.option("--year", type=int, required=True, help="Report year")
@click.option("--month", type=int, required=True, help="Report month (1-12)")
@click.option("--output", type=click.Path(), default=None, help="Save report to file")
def monthly_report(year, month, output):
    """Generate monthly CFO report."""
    if month < 1 or month > 12:
        raise click.BadParameter("Month must be between 1 and 12")

    if Account is None or Asset is None or AssetSnapshot is None or MonthlyCFOReport is None:
        raise NotImplementedError("Removed in data-model refactor — feature needs rewrite")

    with get_session() as session:
        accounts = session.query(Account).all()
        assets = session.query(Asset).all()
        snapshots = session.query(AssetSnapshot).all()

        reporter = MonthlyCFOReport()
        report_text = reporter.generate(
            year, month, accounts, assets, snapshots
        )

    if output:
        with open(output, "w") as f:
            f.write(report_text)
        click.echo(f"✅ Report saved to {output}")
    else:
        click.echo(report_text)


@click.command("alerts")
@click.option(
    "--severity",
    type=click.Choice(["critical", "warning", "info"]),
    default=None,
    help="Filter by severity level",
)
def alerts(severity):
    """Show triggered alerts."""
    if Account is None or AssetSnapshot is None or AlertEngine is None:
        raise NotImplementedError("Removed in data-model refactor — feature needs rewrite")
    rules = _build_alert_rules()

    with get_session() as session:
        accounts = session.query(Account).all()
        snapshots = session.query(AssetSnapshot).all()

        engine = AlertEngine(rules)
        all_alerts = engine.check_all(accounts, snapshots)

    if severity:
        all_alerts = [a for a in all_alerts if a.severity == severity]

    if not all_alerts:
        click.echo("No alerts triggered.")
        return

    for alert in all_alerts:
        icon = {
            "critical": "🔴",
            "warning": "🟡",
            "info": "🟢",
        }.get(alert.severity, "⚪")
        click.echo(
            f"{icon} [{alert.severity.upper()}] "
            f"{alert.category}: {alert.message}"
        )
