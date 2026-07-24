from dataclasses import dataclass


@dataclass
class DimensionScore:
    name: str
    score: float
    status: str
    confidence: str
    message: str


CONFIDENCE_MULTIPLIERS = {"high": 1.0, "medium": 0.8, "low": 0.5}


class HealthScoreCalculator:
    def __init__(self, weights: dict[str, float], status_weights: dict[str, float]):
        self._weights = weights
        self._status_weights = status_weights

    def calculate(self, dimensions: list[DimensionScore]) -> dict:
        if not dimensions:
            return {"total_score": 0, "overall_status": "unknown", "overall_confidence": "low"}

        total_score = 0
        total_weight = 0

        for dim in dimensions:
            weight = self._weights.get(dim.name, 0)
            base_score = self._status_weights.get(dim.status, dim.score)
            multiplier = CONFIDENCE_MULTIPLIERS.get(dim.confidence, 0.5)
            adjusted_score = base_score * multiplier
            total_score += adjusted_score * weight
            total_weight += weight

        final_score = total_score / total_weight if total_weight > 0 else 0
        overall_status = self._get_status(final_score)
        overall_confidence = self._get_overall_confidence(dimensions)

        return {
            "total_score": round(final_score, 1),
            "overall_status": overall_status,
            "overall_confidence": overall_confidence,
        }

    def _get_status(self, score: float) -> str:
        if score >= 70:
            return "green"
        elif score >= 40:
            return "yellow"
        else:
            return "red"

    def _get_overall_confidence(self, dimensions: list[DimensionScore]) -> str:
        if not dimensions:
            return "low"
        conf_values = {"high": 1.0, "medium": 0.5, "low": 0.2}
        avg = sum(conf_values.get(d.confidence, 0.2) for d in dimensions) / len(dimensions)
        if avg >= 0.8:
            return "high"
        elif avg >= 0.5:
            return "medium"
        else:
            return "low"
