from unittest.mock import Mock, patch

import pytest

from src.core.db import get_session, init_db, reset_db
from src.core.fx.fetcher import FxRateFetcher
from src.core.models import FxRate


@pytest.fixture(autouse=True)
def setup_db():
    init_db(":memory:")
    yield
    reset_db()


def test_fetch_rates_returns_dict():
    mock_response = Mock()
    mock_response.json.return_value = {"rates": {"GBP": 0.85, "CNY": 7.8}}
    mock_response.status_code = 200

    with patch("requests.get", return_value=mock_response):
        fetcher = FxRateFetcher()
        rates = fetcher.fetch_rates("2024-01-15")

    assert isinstance(rates, dict)
    assert "GBP" in rates
    assert "CNY" in rates


def test_get_rate_returns_float():
    with get_session() as session:
        session.add(
            FxRate(
                id="test1",
                date="2024-01-15",
                from_currency="EUR",
                to_currency="GBP",
                rate=0.85,
            )
        )

    fetcher = FxRateFetcher()
    rate = fetcher.get_rate("2024-01-15", "EUR", "GBP")

    assert rate == 0.85


def test_get_rate_falls_back_to_previous_day():
    with get_session() as session:
        session.add(
            FxRate(
                id="test1",
                date="2024-01-14",
                from_currency="EUR",
                to_currency="GBP",
                rate=0.84,
            )
        )

    fetcher = FxRateFetcher()
    rate = fetcher.get_rate("2024-01-15", "EUR", "GBP")

    assert rate == 0.84


def test_sync_today_passes_supported_currencies_minus_base_as_quotes():
    fetcher = FxRateFetcher()
    mock_response = Mock()
    mock_response.json.return_value = [
        {"base": "CNY", "quote": "USD", "rate": 0.14},
        {"base": "CNY", "quote": "GBP", "rate": 0.11},
    ]
    mock_response.raise_for_status = Mock()

    with patch("requests.get", return_value=mock_response) as mock_get, patch.object(
        fetcher, "fetch_rates_v2", return_value={"USD": 0.14, "GBP": 0.11}
    ) as mock_fetch:
        result = fetcher.sync_today(base_currency="CNY", currencies=["CNY", "USD", "GBP"])

    mock_fetch.assert_called_once()
    args, kwargs = mock_fetch.call_args
    assert kwargs.get("quotes") == ["USD", "GBP"] or args[-1] == ["USD", "GBP"]
    assert result["base_currency"] == "CNY"


def test_sync_today_default_currencies_when_none():
    fetcher = FxRateFetcher()
    with patch.object(fetcher, "fetch_rates_v2", return_value={}) as mock_fetch:
        fetcher.sync_today(base_currency="CNY")
    _, kwargs = mock_fetch.call_args
    quotes = kwargs.get("quotes")
    assert quotes == ["USD", "GBP", "EUR", "JPY", "HKD"]


def test_major_currencies_constant_removed():
    import src.core.fx.fetcher as mod
    assert not hasattr(mod, "MAJOR_CURRENCIES")
