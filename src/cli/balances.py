from collections import defaultdict

import click

from src.core.config import load_accounts_config
from src.core.db import get_session

try:
    from src.core.models import Asset
except ImportError:
    # Refactored: Asset model removed. CLI will be rewritten.
    Asset = None


@click.command("balances")
def balances():
    """Show balance summary across all accounts."""
    if Asset is None:
        raise NotImplementedError("Removed in data-model refactor — feature needs rewrite")
    accounts_config = load_accounts_config()
    account_names = {a.id: a.name for a in accounts_config.accounts}

    with get_session() as session:
        assets = session.query(Asset).order_by(Asset.account_id).all()

        if not assets:
            click.echo("No assets found. Use 'minifi add-asset' to add assets.")
            return

        by_account = defaultdict(list)
        for a in assets:
            by_account[a.account_id].append(a)

        totals_by_currency = defaultdict(float)
        for account_id, account_assets in sorted(by_account.items()):
            name = account_names.get(account_id, account_id)
            click.echo(f"\n{account_id} ({name}):")
            for a in account_assets:
                click.echo(
                    f"  {a.asset_type:<10s} {a.name:<20s}"
                    f" {a.market_value:>12,.2f} {a.currency}"
                )
                totals_by_currency[a.currency] += a.market_value

        click.echo("\n" + "=" * 50)
        click.echo("Summary by currency:")
        for currency, total in sorted(totals_by_currency.items()):
            click.echo(f"  {currency}: {total:>12,.2f}")
