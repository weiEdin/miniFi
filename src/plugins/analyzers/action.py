from src.core.registry import PluginRegistry
from src.plugins.analyzers.base import AnalyzerBase, HealthDimension


class ActionAnalyzer(AnalyzerBase):
    analyzer_id = "action"
    analyzer_name = "Action Items"

    def __init__(self, pending_actions: int = 0):
        self.pending_actions = pending_actions

    def analyze(self, snapshot) -> HealthDimension:
        pending = self.pending_actions

        if pending == 0:
            status = "green"
        elif pending <= 3:
            status = "yellow"
        else:
            status = "red"

        confidence = "high"

        return HealthDimension(
            name="action",
            score=pending,
            status=status,
            confidence=confidence,
            message=f"{pending} pending actions",
        )


PluginRegistry.register_analyzer(ActionAnalyzer)
