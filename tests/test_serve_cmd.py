from unittest.mock import patch

from click.testing import CliRunner

from src.cli.main import cli


def test_serve_help():
    runner = CliRunner()
    result = runner.invoke(cli, ["serve", "--help"])
    assert result.exit_code == 0
    assert "--host" in result.output
    assert "--port" in result.output
    assert "--reload" in result.output


def test_serve_default_host_and_port():
    runner = CliRunner()
    with patch("src.cli.serve.uvicorn.run") as mock_run:
        result = runner.invoke(cli, ["serve"])
        assert result.exit_code == 0
        mock_run.assert_called_once()
        args, kwargs = mock_run.call_args
        assert kwargs.get("host") == "127.0.0.1" or args[1] == "127.0.0.1"
        assert kwargs.get("port") == 8000 or args[2] == 8000


def test_serve_custom_host_and_port():
    runner = CliRunner()
    with patch("src.cli.serve.uvicorn.run") as mock_run:
        result = runner.invoke(cli, ["serve", "--host", "0.0.0.0", "--port", "9000"])
        assert result.exit_code == 0
        mock_run.assert_called_once()
        args, kwargs = mock_run.call_args
        assert kwargs.get("host") == "0.0.0.0" or args[1] == "0.0.0.0"
        assert kwargs.get("port") == 9000 or args[2] == 9000


def test_serve_reload_flag():
    runner = CliRunner()
    with patch("src.cli.serve.uvicorn.run") as mock_run:
        result = runner.invoke(cli, ["serve", "--reload"])
        assert result.exit_code == 0
        mock_run.assert_called_once()
        args, kwargs = mock_run.call_args
        assert kwargs.get("reload") is True
