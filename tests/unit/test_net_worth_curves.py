
from types import SimpleNamespace

from src.core.backfill.curves import NetWorthCurves


def _snap(date, value, currency="CNY", domain=None):
    s = SimpleNamespace(date=date, market_value=value, currency=currency)
    if domain is not None:
        s.domain = domain
    return s


def test_generate_curves():
    curves = NetWorthCurves()
    snapshots = [
        _snap("2026-01-01", 100000, "CNY", "CHINA_LIVING"),
        _snap("2026-01-01", 200000, "GBP", "UK_OPERATIONS"),
        _snap("2026-01-02", 105000, "CNY", "CHINA_LIVING"),
        _snap("2026-01-02", 205000, "GBP", "UK_OPERATIONS"),
    ]
    fx = {("GBP", "CNY"): 9.0}

    result = curves.generate(snapshots, fx_rates=fx)

    assert len(result) == 2
    assert result[0]["date"] == "2026-01-01"
    assert result[0]["total_cny"] == 1900000.0
    assert result[0]["by_domain"]["CHINA_LIVING"] == 100000.0
    assert result[0]["by_domain"]["UK_OPERATIONS"] == 1800000.0
    assert result[0]["by_currency"]["CNY"] == 100000.0
    assert result[0]["by_currency"]["GBP"] == 200000.0
    assert result[1]["total_cny"] == 1950000.0


def test_generate_no_fx():
    curves = NetWorthCurves()
    snapshots = [_snap("2026-03-15", 50000, "USD")]
    result = curves.generate(snapshots)

    assert len(result) == 1
    assert result[0]["total_cny"] == 50000.0
    assert result[0]["by_currency"]["USD"] == 50000.0


def test_monthly_points():
    curves = NetWorthCurves()
    daily = [
        {"date": "2026-01-01", "total_cny": 100},
        {"date": "2026-01-15", "total_cny": 110},
        {"date": "2026-01-31", "total_cny": 120},
        {"date": "2026-02-01", "total_cny": 130},
        {"date": "2026-02-15", "total_cny": 140},
    ]

    monthly = curves.monthly_points(daily)

    assert len(monthly) == 2
    assert monthly[0]["date"] == "2026-01-31"
    assert monthly[0]["total_cny"] == 120
    assert monthly[1]["date"] == "2026-02-15"
    assert monthly[1]["total_cny"] == 140


def test_monthly_points_empty():
    curves = NetWorthCurves()
    assert curves.monthly_points([]) == []
