import click

from src.core.fx.fetcher import FxRateFetcher


@click.group("fx")
def fx():
    """Manage exchange rate caches."""
    pass


@fx.command("update")
@click.option("--start", required=True, help="Start date (YYYY-MM-DD).")
@click.option("--end", required=True, help="End date (YYYY-MM-DD).")
def update(start: str, end: str):
    """Fetch and cache exchange rates for a date range."""
    fetcher = FxRateFetcher()
    count = fetcher.update_cache(start, end)
    click.echo(f"Cached {count} new rates from {start} to {end}")


@fx.command("rate")
@click.option("--date", "rate_date", required=True, help="Date (YYYY-MM-DD).")
@click.option("--from-ccy", required=True, help="From currency (e.g., EUR).")
@click.option("--to-ccy", required=True, help="To currency (e.g., GBP).")
def rate(rate_date: str, from_ccy: str, to_ccy: str):
    """Get cached exchange rate for a specific date."""
    fetcher = FxRateFetcher()
    rate_value = fetcher.get_rate(rate_date, from_ccy, to_ccy)

    if rate_value is not None:
        click.echo(f"{from_ccy}/{to_ccy} on {rate_date}: {rate_value}")
    else:
        click.echo(f"No rate found for {from_ccy}/{to_ccy} on {rate_date}")
