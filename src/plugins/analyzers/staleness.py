from datetime import datetime

from src.core.registry import PluginRegistry
from src.plugins.analyzers.base import AnalyzerBase, HealthDimension


class StalenessAnalyzer(AnalyzerBase):
    analyzer_id = "staleness"
    analyzer_name = "Data Freshness"

    STALENESS_DAYS = 14

    def analyze(self, snapshot) -> HealthDimension:
        staleness_days = self.STALENESS_DAYS
        if hasattr(snapshot, "rule_engine") and snapshot.rule_engine:
            try:
                staleness_days = snapshot.rule_engine.get("staleness_days")
            except ValueError:
                pass

        if not snapshot.assets:
            return HealthDimension(
                name="staleness",
                score=0,
                status="red",
                confidence="low",
                message="No assets found",
            )

        now = datetime.now()
        fresh_count = 0
        total_count = 0

        for asset in snapshot.assets:
            last_updated = asset.last_updated
            if last_updated:
                total_count += 1
                last_date = datetime.fromisoformat(last_updated)
                days_old = (now - last_date).days
                if days_old <= staleness_days:
                    fresh_count += 1

        if total_count == 0:
            percentage = 0.0
        else:
            percentage = (fresh_count / total_count) * 100

        if percentage >= 80:
            status, confidence = "green", "high"
        elif percentage >= 50:
            status, confidence = "yellow", "medium"
        else:
            status, confidence = "red", "low"

        return HealthDimension(
            name="staleness",
            score=percentage,
            status=status,
            confidence=confidence,
            message=f"{fresh_count}/{total_count} assets have recent data",
        )


PluginRegistry.register_analyzer(StalenessAnalyzer)
