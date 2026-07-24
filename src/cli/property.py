import click

from src.core.db import get_session

try:
    from src.core.models import Asset, PropertyValuation, RentalTransaction
except ImportError:
    # Refactored: Asset/PropertyValuation/RentalTransaction removed. CLI will be rewritten.
    Asset = None
    PropertyValuation = None
    RentalTransaction = None

try:
    from src.core.property.pnl import PropertyPnL
    from src.core.property.yield_calculator import YieldCalculator
    from src.core.write_layer import WriteLayer
except ImportError:
    PropertyPnL = None
    YieldCalculator = None
    WriteLayer = None


@click.group("property")
def property_group():
    """Property management commands."""
    pass


@property_group.command("add")
@click.option("--id", "prop_id", required=True, help="Property ID")
@click.option("--name", required=True, help="Property name")
@click.option("--address", default="", help="Property address")
@click.option("--bedrooms", type=int, default=0, help="Number of bedrooms")
@click.option("--mortgage-balance", type=float, default=0.0, help="Mortgage balance")
@click.option("--mortgage-rate", type=float, default=0.0, help="Mortgage interest rate (%)")
def property_add(
    prop_id: str, name: str, address: str, bedrooms: int,
    mortgage_balance: float, mortgage_rate: float,
):
    """Add a new property account."""
    if Asset is None:
        raise NotImplementedError("Removed in data-model refactor — feature needs rewrite")
    import json

    with get_session() as session:
        asset = session.get(Asset, prop_id)
        if asset:
            click.echo(f"❌ Property '{prop_id}' already exists.", err=True)
            raise SystemExit(1)

        attrs = {
            "address": address,
            "bedrooms": bedrooms,
            "mortgage_balance": mortgage_balance,
            "mortgage_rate": mortgage_rate,
        }
        asset = Asset(
            id=prop_id,
            account_id="property",
            asset_type="property",
            name=name,
            currency="GBP",
            market_value=0.0,
            confidence="estimated",
            attributes=json.dumps(attrs),
        )
        session.add(asset)
    click.echo(f"✅ Property '{prop_id}' added.")


@property_group.command("list")
def property_list():
    """List all properties."""
    if Asset is None or PropertyValuation is None or YieldCalculator is None:
        raise NotImplementedError("Removed in data-model refactor — feature needs rewrite")
    with get_session() as session:
        assets = session.query(Asset).filter_by(asset_type="property").all()
        if not assets:
            click.echo("No properties found.")
            return

        latest_valuations: dict[str, PropertyValuation] = {}
        for asset in assets:
            val = (
                session.query(PropertyValuation)
                .filter_by(property_id=asset.id)
                .order_by(PropertyValuation.date.desc())
                .first()
            )
            if val:
                latest_valuations[asset.id] = val

        click.echo(
            f"{'ID':<25s} {'Name':<25s} {'Value':>12s} {'LTV':>8s} {'Yield':>8s}"
        )
        click.echo("-" * 80)
        for asset in assets:
            valuation = latest_valuations.get(asset.id)
            value = valuation.estimated_value if valuation else 0.0

            import json

            attrs = json.loads(asset.attributes) if asset.attributes else {}
            mortgage_balance = attrs.get("mortgage_balance", 0.0)
            ltv = YieldCalculator.ltv(mortgage_balance, value)

            annual_rent = 0.0
            year_transactions = [
                t
                for t in asset.rental_transactions
                if t.date.startswith("2025") and t.tx_type == "income"
            ]
            for t in year_transactions:
                annual_rent += t.amount
            gross_yield = YieldCalculator.gross_yield(annual_rent, value)

            click.echo(
                f"{asset.id:<25s} {asset.name:<25s}"
                f" {value:>12,.2f} {ltv:>7.1f}% {gross_yield:>7.1f}%"
            )


@property_group.command("valuation")
@click.option("--property", "prop_id", required=True, help="Property ID")
@click.option("--value", required=True, type=float, help="Estimated value")
@click.option(
    "--confidence", default="estimated",
    help="Confidence level (confirmed/estimated/low)",
)
@click.option("--notes", default=None, help="Notes")
def property_valuation(prop_id: str, value: float, confidence: str, notes: str | None):
    """Add or update property valuation."""
    if WriteLayer is None:
        raise NotImplementedError("Removed in data-model refactor — feature needs rewrite")
    try:
        valuation_id = WriteLayer.write_property_valuation(
            property_id=prop_id,
            estimated_value=value,
            confidence=confidence,
            notes=notes,
        )
        click.echo(f"✅ Valuation {valuation_id}: {value:,.2f} for '{prop_id}'")
    except ValueError as e:
        click.echo(f"❌ {e}", err=True)
        raise SystemExit(1)


@property_group.command("tx")
@click.option("--property", "prop_id", required=True, help="Property ID")
@click.option(
    "--type", "tx_type", required=True,
    type=click.Choice(["income", "expense"]),
    help="Transaction type",
)
@click.option("--category", required=True, help="Category (rent, maintenance, insurance, etc.)")
@click.option("--amount", required=True, type=float, help="Amount")
@click.option("--date", "tx_date", required=True, help="Date (YYYY-MM-DD)")
@click.option("--description", default=None, help="Description")
def property_tx(
    prop_id: str, tx_type: str, category: str,
    amount: float, tx_date: str, description: str | None,
):
    """Record a rental transaction."""
    if WriteLayer is None:
        raise NotImplementedError("Removed in data-model refactor — feature needs rewrite")
    try:
        tx_id = WriteLayer.write_rental_transaction(
            property_id=prop_id,
            date=tx_date,
            tx_type=tx_type,
            category=category,
            amount=amount,
            description=description,
        )
        click.echo(f"✅ Transaction {tx_id}: {tx_type} {amount:,.2f} ({category})")
    except ValueError as e:
        click.echo(f"❌ {e}", err=True)
        raise SystemExit(1)


@property_group.command("pnl")
@click.option("--property", "prop_id", required=True, help="Property ID")
@click.option("--year", required=True, type=int, help="Year for P&L")
def property_pnl(prop_id: str, year: int):
    """Generate P&L statement for a property."""
    if Asset is None or PropertyValuation is None or RentalTransaction is None or PropertyPnL is None:
        raise NotImplementedError("Removed in data-model refactor — feature needs rewrite")
    with get_session() as session:
        asset = session.get(Asset, prop_id)
        if not asset:
            click.echo(f"❌ Property '{prop_id}' not found.", err=True)
            raise SystemExit(1)

        valuations = (
            session.query(PropertyValuation)
            .filter_by(property_id=prop_id)
            .all()
        )
        transactions = (
            session.query(RentalTransaction)
            .filter_by(property_id=prop_id)
            .all()
        )

        result = PropertyPnL.generate(prop_id, year, valuations, transactions)

    click.echo(f"P&L for {prop_id} — {year}")
    click.echo("=" * 50)
    click.echo(f"  Total Income:    {result['total_income']:>12,.2f}")
    click.echo(f"  Total Expenses:  {result['total_expenses']:>12,.2f}")
    click.echo(f"  Net Income:      {result['net_income']:>12,.2f}")
    if result["expense_breakdown"]:
        click.echo("\n  Expense Breakdown:")
        for cat, amt in sorted(result["expense_breakdown"].items()):
            click.echo(f"    {cat:<20s} {amt:>12,.2f}")
    if result["start_value"] or result["end_value"]:
        click.echo(f"\n  Start Value:     {result['start_value']:>12,.2f}")
        click.echo(f"  End Value:       {result['end_value']:>12,.2f}")
        click.echo(f"  Value Change:    {result['value_change']:>12,.2f}")
