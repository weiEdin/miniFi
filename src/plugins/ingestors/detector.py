from pathlib import Path

from src.plugins.ingestors.base import IngestorBase
from src.plugins.ingestors.csv_parser import CsvParser


class FileDetector:
    """Detect the appropriate parser for a given file."""

    def __init__(self) -> None:
        self.parsers: dict[str, IngestorBase] = {
            "csv_parser": CsvParser(),
        }

    def detect(self, file_path: Path) -> str | None:
        """Return the parser_id of the first matching parser, or None."""
        for parser_id, parser in self.parsers.items():
            try:
                if parser.detect(file_path):
                    return parser_id
            except Exception:
                continue
        return None

    def detect_batch(self, dir_path: Path) -> dict[str, str | None]:
        """Detect format for all files in a directory. Maps filename -> parser_id (or None)."""
        results: dict[str, str | None] = {}
        base = Path(dir_path)

        for entry in base.iterdir():
            if entry.is_file():
                results[entry.name] = self.detect(entry)

        return results
