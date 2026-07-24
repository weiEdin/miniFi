

from src.core.backfill.trends import TrendAnalyzer


def _monthly(date: str, total_cny: float) -> dict:
    return {"date": date, "total_cny": total_cny}


def test_analyze_trend_growth():
    data = [
        _monthly("2026-01-31", 800_000),
        _monthly("2026-02-28", 900_000),
        _monthly("2026-03-31", 1_050_000),
        _monthly("2026-04-30", 1_200_000),
    ]
    analyzer = TrendAnalyzer()
    result = analyzer.analyze(data)

    assert result["period"] == "2026-01 to 2026-04"
    assert result["start_value"] == 800_000
    assert result["end_value"] == 1_200_000
    assert result["change_pct"] == 50.0
    assert result["max_drawdown"] == 0.0
    assert len(result["milestones"]) == 1
    assert result["milestones"][0]["threshold"] == 1_000_000
    assert result["milestones"][0]["direction"] == "above"


def test_analyze_trend_drawdown():
    data = [
        _monthly("2026-01-31", 1_200_000),
        _monthly("2026-02-28", 1_100_000),
        _monthly("2026-03-31", 900_000),
        _monthly("2026-04-30", 950_000),
    ]
    analyzer = TrendAnalyzer()
    result = analyzer.analyze(data)

    assert result["period"] == "2026-01 to 2026-04"
    assert result["start_value"] == 1_200_000
    assert result["end_value"] == 950_000
    assert round(result["change_pct"], 2) == -20.83
    assert result["max_drawdown"] == 25.0
    assert len(result["milestones"]) == 1
    assert result["milestones"][0]["threshold"] == 1_000_000
    assert result["milestones"][0]["direction"] == "below"


def test_analyze_empty():
    analyzer = TrendAnalyzer()
    result = analyzer.analyze([])

    assert result["period"] == ""
    assert result["start_value"] == 0.0
    assert result["end_value"] == 0.0
    assert result["change_pct"] == 0.0
    assert result["max_drawdown"] == 0.0
    assert result["milestones"] == []


def test_max_drawdown_single_point():
    analyzer = TrendAnalyzer()
    assert analyzer._max_drawdown([_monthly("2026-01-31", 100_000)]) == 0.0
