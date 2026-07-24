from abc import ABC, abstractmethod
from dataclasses import dataclass
from typing import Any


@dataclass
class HealthDimension:
    name: str
    score: float
    status: str
    confidence: str
    message: str
    details: dict[str, Any] | None = None


class AnalyzerBase(ABC):
    analyzer_id: str = ""
    analyzer_name: str = ""

    @abstractmethod
    def analyze(self, snapshot: Any) -> HealthDimension:
        pass
