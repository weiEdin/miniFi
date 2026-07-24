from dataclasses import dataclass, field
from pathlib import Path


@dataclass
class FileResult:
    file_path: str
    status: str  # "imported", "skipped", "error"
    parser_id: str | None = None
    records_count: int = 0
    error_message: str | None = None

    @classmethod
    def skipped(cls, file_path: Path, reason: str):
        return cls(file_path=str(file_path), status="skipped", error_message=reason)

    @classmethod
    def error(cls, file_path: Path, reason: str):
        return cls(file_path=str(file_path), status="error", error_message=reason)


@dataclass
class ImportResult:
    files_processed: int = 0
    files_imported: int = 0
    files_skipped: int = 0
    files_error: int = 0
    total_records: int = 0
    results: list = field(default_factory=list)


class BatchImportRunner:
    def import_directory(self, directory: Path) -> ImportResult:
        """Process all files in directory recursively."""
        result = ImportResult()
        if not directory.exists():
            return result

        for file_path in sorted(directory.rglob("*")):
            if file_path.is_file():
                file_result = self._import_file(file_path)
                result.results.append(file_result)
                result.files_processed += 1
                if file_result.status == "imported":
                    result.files_imported += 1
                    result.total_records += file_result.records_count
                elif file_result.status == "skipped":
                    result.files_skipped += 1
                elif file_result.status == "error":
                    result.files_error += 1
        return result

    def _import_file(self, file_path: Path) -> FileResult:
        """Detect format and import single file.
        Phase 6: Returns skipped (no parsers implemented yet)."""
        return FileResult.skipped(file_path, "No parser available")
