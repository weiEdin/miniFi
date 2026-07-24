import pytest

from src.core.cushion.calculator import SafetyCushionCalculator


@pytest.fixture
def calc():
    rules = {
        "cushion": {
            "rmb": {"monthly_expenses": 15000, "target_months": 6},
            "gbp": {"barclays_min": 300, "chase_buffer": 500},
        }
    }
    return SafetyCushionCalculator(rules)


def test_rmb_green_scenario(calc):
    result = calc.calculate_rmb([100000], 15000)
    assert result["total_cash"] == 100000
    assert result["months_covered"] == pytest.approx(6.67, abs=0.01)
    assert result["status"] == "green"
    assert result["gap"] == 0.0


def test_rmb_red_scenario(calc):
    result = calc.calculate_rmb([30000], 15000)
    assert result["total_cash"] == 30000
    assert result["months_covered"] == pytest.approx(2.0, abs=0.01)
    assert result["status"] == "red"
    assert result["gap"] == 60000.0


def test_rmb_multiple_accounts(calc):
    result = calc.calculate_rmb([50000, 40000, 10000], 15000)
    assert result["total_cash"] == 100000
    assert result["status"] == "green"


def test_rmb_zero_balances(calc):
    result = calc.calculate_rmb([0, 0], 15000)
    assert result["total_cash"] == 0
    assert result["months_covered"] == 0.0
    assert result["status"] == "red"
    assert result["gap"] == 90000.0


def test_rmb_zero_expenses():
    rules = {"cushion": {"rmb": {"monthly_expenses": 0, "target_months": 6}}}
    calc = SafetyCushionCalculator(rules)
    result = calc.calculate_rmb([50000], 0)
    assert result["months_covered"] == 0.0


def test_gbp_green_scenario(calc):
    result = calc.calculate_gbp(500, 600)
    assert result["barclays_balance"] == 500
    assert result["barclays_headroom"] == 200
    assert result["status"] == "green"
    assert result["can_top_up"] is False


def test_gbp_red_scenario(calc):
    result = calc.calculate_gbp(100, 600)
    assert result["barclays_headroom"] == -200
    assert result["status"] == "red"
    assert result["can_top_up"] is True


def test_gbp_red_insufficient_chase(calc):
    result = calc.calculate_gbp(100, 200)
    assert result["status"] == "red"
    assert result["can_top_up"] is False


def test_gbp_zero_balances(calc):
    result = calc.calculate_gbp(0, 0)
    assert result["barclays_headroom"] == -300
    assert result["status"] == "red"
    assert result["can_top_up"] is False


def test_default_rules():
    calc = SafetyCushionCalculator({})
    result = calc.calculate_rmb([100000], 15000)
    assert result["target_months"] == 6
    assert result["status"] == "green"

    gbp = calc.calculate_gbp(400, 600)
    assert gbp["barclays_minimum"] == 300
    assert gbp["chase_buffer_target"] == 500
    assert gbp["status"] == "green"
