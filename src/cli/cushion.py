import click
import yaml

from src.core.config import CONFIG_DIR
from src.core.cushion.calculator import SafetyCushionCalculator
from src.core.cushion.pipeline import PaymentPipelineMonitor
from src.core.db import get_session

try:
    from src.core.models import Account, Asset, AssetSnapshot
except ImportError:
    # Refactored: Asset/AssetSnapshot models removed. CLI will be rewritten.
    Account = None
    Asset = None
    AssetSnapshot = None


def _load_rules_raw() -> dict:
    with open(CONFIG_DIR / "rules.yaml") as f:
        return yaml.safe_load(f) or {}


@click.command("cushion")
def cushion():
    """Show RMB safety cushion status."""
    if Account is None or Asset is None:
        raise NotImplementedError("Removed in data-model refactor — feature needs rewrite")
    rules = _load_rules_raw()
    calc = SafetyCushionCalculator(rules)

    with get_session() as session:
        accounts = session.query(Account).filter_by(currency="CNY").all()
        cash_balances = []
        for acct in accounts:
            assets = (
                session.query(Asset)
                .filter_by(account_id=acct.id, asset_type="cash")
                .all()
            )
            for asset in assets:
                cash_balances.append(asset.market_value or 0.0)

        result = calc.calculate_rmb(cash_balances, monthly_expenses=0.0)

    status_icon = "🟢" if result["status"] == "green" else "🔴"
    click.echo(f"\n{status_icon} RMB Safety Cushion")
    click.echo(f"  Total cash:          ¥{result['total_cash']:>12,.2f}")
    click.echo(f"  Monthly expenses:    ¥{result['monthly_expenses']:>12,.2f}")
    click.echo(f"  Months covered:       {result['months_covered']:>12.2f}")
    click.echo(f"  Target months:        {result['target_months']:>12}")
    if result["gap"] > 0:
        click.echo(f"  Gap to target:      ¥{result['gap']:>12,.2f}")
    click.echo()


@click.command("pipeline")
def pipeline():
    """Show GBP payment pipeline status."""
    if Account is None or AssetSnapshot is None:
        raise NotImplementedError("Removed in data-model refactor — feature needs rewrite")
    rules = _load_rules_raw()
    monitor = PaymentPipelineMonitor(rules)

    with get_session() as session:
        accounts = session.query(Account).filter_by(currency="GBP").all()
        account_dicts = [
            {"id": a.id, "name": a.name} for a in accounts
        ]

        snapshots = []
        for acct in accounts:
            snaps = (
                session.query(AssetSnapshot)
                .join(Asset, AssetSnapshot.asset_id == Asset.id)
                .filter(Asset.account_id == acct.id)
                .all()
            )
            for snap in snaps:
                snapshots.append({
                    "account_id": acct.id,
                    "date": snap.date,
                    "balance": snap.market_value or 0.0,
                })

    result = monitor.check_pipeline(account_dicts, snapshots)

    status_icon = {
        "green": "🟢",
        "yellow": "🟡",
        "red": "🔴",
    }.get(result["overall_status"], "⚪")

    click.echo(f"\n{status_icon} GBP Payment Pipeline")
    b = result["barclays"]
    click.echo(
        f"  Barclays:  £{b['balance']:>10,.2f}"
        f"  (min £{b['minimum']:.2f}, headroom £{b['headroom']:.2f})"
        f"  [{b['status']}]"
    )
    ch = result["chase"]
    click.echo(
        f"  Chase:     £{ch['balance']:>10,.2f}"
        f"  (buffer target £{ch['buffer_target']:.2f}"
        f", can top up: {ch['can_top_up']})"
    )
    if result["alerts"]:
        click.echo()
        for alert in result["alerts"]:
            click.echo(f"  ⚠ {alert}")
    click.echo()
