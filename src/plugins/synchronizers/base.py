from abc import ABC, abstractmethod
from dataclasses import dataclass, field


@dataclass
class SyncResult:
    created: int = 0
    updated: int = 0
    deleted: int = 0
    errors: list[str] = field(default_factory=list)


class SynchronizerBase(ABC):
    provider_id: str = ""
    provider_name: str = ""

    @abstractmethod
    def sync(self, config) -> SyncResult:
        pass

    @abstractmethod
    def test_connection(self, config) -> dict:
        pass
