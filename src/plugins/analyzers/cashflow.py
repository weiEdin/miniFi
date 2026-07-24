from src.core.registry import PluginRegistry
from src.plugins.analyzers.base import AnalyzerBase, HealthDimension


class CashflowAnalyzer(AnalyzerBase):
    analyzer_id = "cashflow"
    analyzer_name = "Cashflow"

    def __init__(self, monthly_income: float = 0, monthly_expenses: float = 0):
        self.monthly_income = monthly_income
        self.monthly_expenses = monthly_expenses

    def analyze(self, snapshot) -> HealthDimension:
        if self.monthly_expenses > 0:
            ratio = self.monthly_income / self.monthly_expenses
        else:
            ratio = 0

        if ratio >= 1.5:
            status = "green"
        elif ratio >= 1.0:
            status = "yellow"
        else:
            status = "red"

        confidence = "high" if self.monthly_income > 0 else "low"

        return HealthDimension(
            name="cashflow",
            score=ratio,
            status=status,
            confidence=confidence,
            message=f"Income/Expense ratio: {ratio:.2f}",
        )


PluginRegistry.register_analyzer(CashflowAnalyzer)
