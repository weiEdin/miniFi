from unittest.mock import patch

import pytest
from click.testing import CliRunner

from src.cli.main import cli
from src.core.db import init_db, reset_db


@pytest.fixture(autouse=True)
def setup_db():
    init_db(":memory:")
    yield
    reset_db()


def test_fx_update_command():
    runner = CliRunner()

    with patch("src.core.fx.fetcher.FxRateFetcher.fetch_rates") as mock_fetch:
        mock_fetch.return_value = {"GBP": 0.85, "CNY": 7.8}

        # Patch update_cache to make iteration bounded; avoid network.
        with patch("src.core.fx.fetcher.FxRateFetcher.update_cache", return_value=2):
            result = runner.invoke(
                cli, ["fx", "update", "--start", "2024-01-01", "--end", "2024-01-02"]
            )

    assert result.exit_code == 0
    assert "Cached" in result.output


def test_fx_rate_command_with_data():
    from src.core.db import get_session
    from src.core.models import FxRate

    with get_session() as session:
        session.add(FxRate(
            id="test_eur_gbp",
            date="2024-01-15",
            from_currency="EUR",
            to_currency="GBP",
            rate=0.85,
        ))

    runner = CliRunner()
    result = runner.invoke(
        cli,
        [
            "fx", "rate",
            "--date", "2024-01-15",
            "--from-ccy", "EUR",
            "--to-ccy", "GBP",
        ],
    )

    assert result.exit_code == 0
    assert "EUR/GBP" in result.output
    assert "0.85" in result.output


def test_fx_rate_command_missing():
    runner = CliRunner()
    result = runner.invoke(
        cli,
        [
            "fx", "rate",
            "--date", "2099-12-31",
            "--from-ccy", "EUR",
            "--to-ccy", "GBP",
        ],
    )

    assert result.exit_code == 0
    assert "No rate found" in result.output


def test_fx_help_lists_subcommands():
    runner = CliRunner()
    result = runner.invoke(cli, ["fx", "--help"])

    assert result.exit_code == 0
    assert "update" in result.output
    assert "rate" in result.output
