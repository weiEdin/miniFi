from click.testing import CliRunner

from src.cli.main import cli


def test_cli_help():
    runner = CliRunner()
    result = runner.invoke(cli, ["--help"])
    assert result.exit_code == 0
    assert "add-asset" in result.output
    assert "list-assets" in result.output
    assert "balances" in result.output
    assert "doctor" in result.output


def test_add_asset_help():
    runner = CliRunner()
    result = runner.invoke(cli, ["add-asset", "--help"])
    assert result.exit_code == 0
    assert "--account" in result.output
    assert "--type" in result.output
    assert "--value" in result.output


def test_list_assets_help():
    runner = CliRunner()
    result = runner.invoke(cli, ["list-assets", "--help"])
    assert result.exit_code == 0
    assert "--account" in result.output
