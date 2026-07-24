import pytest

from src.core.health_score import DimensionScore, HealthScoreCalculator


def test_calculate_with_high_confidence():
    weights = {"liquidity": 0.25, "cashflow": 0.15}
    status_weights = {"green": 85, "yellow": 55, "red": 20}
    calculator = HealthScoreCalculator(weights, status_weights)

    dimensions = [
        DimensionScore("liquidity", 85, "green", "high", "ok"),
        DimensionScore("cashflow", 60, "yellow", "high", "warning"),
    ]

    result = calculator.calculate(dimensions)
    assert result["total_score"] > 0
    assert result["overall_status"] in ["green", "yellow", "red"]
    assert result["overall_confidence"] == "high"


def test_calculate_with_low_confidence():
    weights = {"liquidity": 0.25}
    status_weights = {"green": 85, "yellow": 55, "red": 20}
    calculator = HealthScoreCalculator(weights, status_weights)

    dimensions = [
        DimensionScore("liquidity", 85, "green", "low", "missing data"),
    ]

    result = calculator.calculate(dimensions)
    assert result["total_score"] == 85 * 0.5
    assert result["overall_confidence"] == "low"


def test_calculate_empty_dimensions():
    weights = {"liquidity": 0.25}
    status_weights = {"green": 85, "yellow": 55, "red": 20}
    calculator = HealthScoreCalculator(weights, status_weights)

    result = calculator.calculate([])
    assert result["total_score"] == 0
    assert result["overall_status"] == "unknown"
