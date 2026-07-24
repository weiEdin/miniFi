from abc import ABC, abstractmethod
from typing import Any


class ReporterBase(ABC):
    reporter_id: str = ""
    reporter_name: str = ""

    @abstractmethod
    def generate(self, snapshot: Any, health_result: Any) -> dict[str, Any]:
        pass
