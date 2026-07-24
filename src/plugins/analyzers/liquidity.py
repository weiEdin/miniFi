from src.core.registry import PluginRegistry
from src.plugins.analyzers.base import AnalyzerBase, HealthDimension


class LiquidityAnalyzer(AnalyzerBase):
    analyzer_id = "liquidity"
    analyzer_name = "Liquidity"

    def __init__(self, monthly_expenses: float = 0):
        self.monthly_expenses = monthly_expenses

    def analyze(self, snapshot) -> HealthDimension:
        green_months = 6
        yellow_months = 3

        if hasattr(snapshot, "rule_engine") and snapshot.rule_engine:
            try:
                green_months = snapshot.rule_engine.get("green_months")
            except ValueError:
                pass
            try:
                yellow_months = snapshot.rule_engine.get("yellow_months")
            except ValueError:
                pass

        liquid_assets = 0
        for asset in snapshot.assets:
            if asset.asset_type in ("cash", "savings"):
                liquid_assets += asset.market_value or 0

        if self.monthly_expenses > 0:
            months = liquid_assets / self.monthly_expenses
        else:
            months = 0

        if months >= green_months:
            status = "green"
        elif months >= yellow_months:
            status = "yellow"
        else:
            status = "red"

        return HealthDimension(
            name="liquidity",
            score=months,
            status=status,
            confidence="high" if months > 0 else "low",
            message=f"{months:.1f} months of expenses covered",
        )


PluginRegistry.register_analyzer(LiquidityAnalyzer)
