from src.core.registry import PluginRegistry
from src.plugins.analyzers.base import AnalyzerBase, HealthDimension


class DebtAnalyzer(AnalyzerBase):
    analyzer_id = "debt"
    analyzer_name = "Debt"

    def analyze(self, snapshot) -> HealthDimension:
        green_threshold = 30
        yellow_threshold = 50

        if hasattr(snapshot, "rule_engine") and snapshot.rule_engine:
            try:
                green_threshold = snapshot.rule_engine.get("debt_green")
            except ValueError:
                pass
            try:
                yellow_threshold = snapshot.rule_engine.get("debt_yellow")
            except ValueError:
                pass

        total_assets = sum(a.market_value or 0 for a in snapshot.assets if (a.market_value or 0) > 0)
        total_liabilities = sum(abs(a.market_value or 0) for a in snapshot.assets if (a.market_value or 0) < 0)

        if total_assets > 0:
            ratio = (total_liabilities / total_assets) * 100
        else:
            ratio = 100.0 if total_liabilities > 0 else 0.0

        if ratio < green_threshold:
            status = "green"
        elif ratio < yellow_threshold:
            status = "yellow"
        else:
            status = "red"

        confidence = "high" if total_assets > 0 else "low"

        return HealthDimension(
            name="debt",
            score=ratio,
            status=status,
            confidence=confidence,
            message=f"Debt/Asset ratio: {ratio:.1f}%",
        )


PluginRegistry.register_analyzer(DebtAnalyzer)
