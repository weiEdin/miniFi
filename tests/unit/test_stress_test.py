import pytest

from src.core.cushion.stress import StressTest


@pytest.fixture
def st():
    return StressTest()


def test_currency_shock_basic(st):
    positions = [
        {"currency": "GBP", "amount": 1000, "cny_value": 9200},
        {"currency": "USD", "amount": 500, "cny_value": 3600},
    ]
    result = st.currency_shock(positions, 10)
    assert result["original_total_cny"] == 12800
    assert result["shocked_total_cny"] == pytest.approx(14080)
    assert result["impact_cny"] == pytest.approx(1280)
    assert result["impact_pct"] == 10
    assert len(result["by_position"]) == 2
    assert result["by_position"][0]["impact_cny"] == pytest.approx(920)
    assert result["by_position"][1]["impact_cny"] == pytest.approx(360)


def test_currency_shock_negative(st):
    positions = [{"currency": "GBP", "amount": 2000, "cny_value": 18400}]
    result = st.currency_shock(positions, -5)
    assert result["original_total_cny"] == 18400
    assert result["shocked_total_cny"] == pytest.approx(17480)
    assert result["impact_cny"] == pytest.approx(-920)


def test_currency_shock_empty(st):
    result = st.currency_shock([], 10)
    assert result["original_total_cny"] == 0
    assert result["shocked_total_cny"] == 0
    assert result["impact_cny"] == 0


def test_void_period_basic(st):
    result = st.void_period(monthly_rent=8000, months=2, monthly_expenses=3000)
    assert result["lost_rent"] == 16000
    assert result["ongoing_costs"] == 6000
    assert result["net_impact"] == 22000
    assert result["months_of_rent_lost"] == 2


def test_void_period_no_expenses(st):
    result = st.void_period(monthly_rent=5000, months=3)
    assert result["lost_rent"] == 15000
    assert result["ongoing_costs"] == 0
    assert result["net_impact"] == 15000
    assert result["months_of_rent_lost"] == 3


def test_void_period_single_month(st):
    result = st.void_period(monthly_rent=6000, months=1, monthly_expenses=2000)
    assert result["lost_rent"] == 6000
    assert result["ongoing_costs"] == 2000
    assert result["net_impact"] == 8000
