from src.core.registry import PluginRegistry
from src.plugins.analyzers.base import AnalyzerBase, HealthDimension


class ConcentrationAnalyzer(AnalyzerBase):
    analyzer_id = "concentration"
    analyzer_name = "Concentration"

    def analyze(self, snapshot) -> HealthDimension:
        green_threshold = 30
        yellow_threshold = 75

        if hasattr(snapshot, "rule_engine") and snapshot.rule_engine:
            try:
                green_threshold = snapshot.rule_engine.get("concentration_green")
            except ValueError:
                pass
            try:
                yellow_threshold = snapshot.rule_engine.get("concentration_yellow")
            except ValueError:
                pass

        total = sum(a.market_value or 0 for a in snapshot.assets)
        if total == 0:
            return HealthDimension(
                name="concentration",
                score=0,
                status="red",
                confidence="low",
                message="No assets found",
            )

        max_asset = max((a.market_value or 0) for a in snapshot.assets)
        concentration = (max_asset / total) * 100

        if concentration < green_threshold:
            status = "green"
        elif concentration < yellow_threshold:
            status = "yellow"
        else:
            status = "red"

        return HealthDimension(
            name="concentration",
            score=concentration,
            status=status,
            confidence="high",
            message=f"Max single asset: {concentration:.1f}%",
        )


PluginRegistry.register_analyzer(ConcentrationAnalyzer)
