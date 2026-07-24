import click

from src.core.write_layer import WriteLayer


@click.command("add-asset")
@click.option("--account", required=True, help="Account ID from accounts.yaml")
@click.option(
    "--type", "asset_type", required=True,
    help="Asset type (cash, property, stock, etc.)",
)
@click.option("--name", required=True, help="Asset name")
@click.option(
    "--currency", required=True,
    help="Currency code (CNY, GBP, USD)",
)
@click.option("--value", required=True, type=float, help="Market value")
@click.option("--source-file", default=None, help="Source file path (optional)")
def add_asset(
    account: str, asset_type: str, name: str,
    currency: str, value: float, source_file: str | None,
):
    """Add or update a manually-tracked asset."""
    try:
        asset_id = WriteLayer.write_asset_snapshot(
            account_id=account,
            asset_type=asset_type,
            name=name,
            currency=currency,
            value=value,
            source_file=source_file,
        )
        click.echo(f"✅ {asset_id}: {value} {currency}")
    except ValueError as e:
        click.echo(f"❌ {e}", err=True)
        raise SystemExit(1)
