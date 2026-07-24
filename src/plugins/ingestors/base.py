from abc import ABC, abstractmethod
from dataclasses import dataclass
from pathlib import Path


@dataclass
class ParsedRecord:
    source_type: str
    raw_json: str
    confidence: float = 1.0


class IngestorBase(ABC):
    parser_id: str = ""
    parser_name: str = ""

    @abstractmethod
    def detect(self, file_path: Path) -> bool:
        pass

    @abstractmethod
    def parse(self, file_path: Path) -> list[ParsedRecord]:
        pass
