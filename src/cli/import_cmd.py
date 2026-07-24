import shutil
from pathlib import Path

import click

from src.core.config import load_accounts_config
from src.core.data.paths import DataPaths
from src.plugins.ingestors.detector import FileDetector


def _account_slug(name: str) -> str:
    return name.lower().replace(" ", "_")


@click.command("import")
@click.option(
    "--data-dir", default="data", type=click.Path(path_type=Path),
    help="Data directory path.",
)
@click.option("--retry-failed", is_flag=True, help="Retry files from the failed/ directory.")
@click.option("--account", default=None, help="Filter by specific account id.")
def import_cmd(data_dir: Path, retry_failed: bool, account: str | None):
    """Import financial data from raw files (or retry failed files)."""
    accounts_config = load_accounts_config()
    accounts = accounts_config.accounts
    if account:
        accounts = [a for a in accounts if a.id == account]
        if not accounts:
            click.echo(f"No matching account for id '{account}'.")
            return

    data_paths = DataPaths(base_dir=str(data_dir))
    detector = FileDetector()

    total_processed = 0
    total_skipped = 0
    all_account_slugs = [_account_slug(a.name) for a in accounts_config.accounts]
    data_paths.ensure_structure(all_account_slugs)

    any_files = False
    for acc in accounts:
        slug = _account_slug(acc.name)

        if retry_failed:
            source_dir = data_paths.get_failed_dir(slug)
        else:
            source_dir = data_paths.get_raw_dir(slug)
        if not source_dir.exists():
            continue

        for entry in sorted(source_dir.iterdir()):
            if not entry.is_file():
                continue

            any_files = True
            parser_id = detector.detect(entry)

            if not parser_id:
                click.echo(f"Skipped (unknown format): {entry.name}")
                total_skipped += 1
                continue

            processing_dir = data_paths.get_processing_dir(slug)
            dest = processing_dir / entry.name
            if dest.exists():
                dest.unlink()
            shutil.move(str(entry), str(dest))
            click.echo(f"Processed ({parser_id}): {entry.name}")
            total_processed += 1

    if not any_files:
        click.echo("No files to import.")
        click.echo("Import complete: 0 files processed")
        return

    click.echo("")
    click.echo(
        f"Import complete: {total_processed} files processed, {total_skipped} skipped"
    )
