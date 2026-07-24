import click

from src.cli.add_asset import add_asset
from src.cli.backfill import batch_import, trend
from src.cli.balances import balances
from src.cli.cushion import cushion, pipeline
from src.cli.doctor import run_doctor
from src.cli.fx import fx
from src.cli.import_cmd import import_cmd
from src.cli.list_assets import list_assets
from src.cli.news import news
from src.cli.property import property_group
from src.cli.report import alerts, report
from src.cli.serve import serve
from src.core.db import init_db, is_db_initialized


@click.group()
@click.pass_context
def cli(ctx):
    ctx.ensure_object(dict)
    if not is_db_initialized():
        init_db()
        ctx.obj["db_initialized"] = True


@cli.command()
def doctor():
    """Validate configuration references."""
    success, messages = run_doctor()
    for msg in messages:
        if success:
            click.echo(f"✅ {msg}")
        else:
            click.echo(f"❌ {msg}")
    if not success:
        raise SystemExit(1)


cli.add_command(add_asset)
cli.add_command(list_assets)
cli.add_command(balances)
cli.add_command(property_group)
cli.add_command(report)
cli.add_command(alerts)
cli.add_command(batch_import)
cli.add_command(trend)
cli.add_command(cushion)
cli.add_command(pipeline)
cli.add_command(news)
cli.add_command(import_cmd)
cli.add_command(fx)
cli.add_command(serve)


if __name__ == "__main__":
    cli()
