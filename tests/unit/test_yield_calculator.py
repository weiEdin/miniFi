import pytest

from src.core.property.yield_calculator import YieldCalculator


def test_gross_yield():
    assert YieldCalculator.gross_yield(12000, 300000) == 4.0


def test_net_yield():
    assert YieldCalculator.net_yield(12000, 3000, 300000) == 3.0


def test_cash_on_cash_return():
    assert YieldCalculator.cash_on_cash_return(9000, 75000) == 12.0


def test_ltv():
    assert YieldCalculator.ltv(200000, 300000) == pytest.approx(66.6667, rel=1e-3)


def test_interest_coverage():
    assert YieldCalculator.interest_coverage(12000, 8000) == 1.5


def test_gross_yield_zero_value():
    assert YieldCalculator.gross_yield(12000, 0) == 0.0


def test_net_yield_zero_value():
    assert YieldCalculator.net_yield(12000, 3000, 0) == 0.0


def test_cash_on_cash_return_zero_invested():
    assert YieldCalculator.cash_on_cash_return(9000, 0) == 0.0


def test_ltv_zero_value():
    assert YieldCalculator.ltv(200000, 0) == 0.0


def test_interest_coverage_zero_interest():
    assert YieldCalculator.interest_coverage(12000, 0) == 0.0


def test_gross_yield_negative_value():
    assert YieldCalculator.gross_yield(12000, -100) == 0.0
