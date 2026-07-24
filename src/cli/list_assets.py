from collections import defaultdict

import click

from src.core.db import get_session

try:
    from src.core.models import Asset
except ImportError:
    # Refactored: Asset model removed. CLI will be rewritten.
    Asset = None


@click.command("list-assets")
@click.option("--account", default=None, help="Filter by account ID")
def list_assets(account: str | None):
    """List all tracked assets, optionally filtered by account."""
    if Asset is None:
        raise NotImplementedError("Removed in data-model refactor — feature needs rewrite")
    with get_session() as session:
        query = session.query(Asset)
        if account:
            query = query.filter_by(account_id=account)
        assets = query.order_by(Asset.account_id, Asset.asset_type).all()

        if not assets:
            click.echo("No assets found.")
            return

        totals = defaultdict(float)
        for a in assets:
            line = (
                f"  {a.account_id:<20s} {a.asset_type:<10s}"
                f" {a.name:<20s} {a.market_value:>12,.2f}"
                f" {a.currency}"
            )
            click.echo(line)
            totals[a.currency] += a.market_value

        click.echo()
        click.echo("Totals:")
        for currency, total in sorted(totals.items()):
            click.echo(f"  {currency}: {total:>12,.2f}")
