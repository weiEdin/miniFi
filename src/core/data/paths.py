from pathlib import Path


class DataPaths:
    """Create and manage the data directory structure."""

    SUBDIRS = ("raw", "processing", "processed", "failed", "parsed")

    def __init__(self, base_dir: str = "data") -> None:
        self.base_dir = Path(base_dir)

    def ensure_structure(self, account_names: list[str]) -> None:
        """Create all required directories for the given accounts."""
        for account_name in account_names:
            for subdir in self.SUBDIRS:
                (self.base_dir / subdir / account_name).mkdir(parents=True, exist_ok=True)

    def get_raw_dir(self, account_name: str) -> Path:
        """Return data/raw/{account_name}/ path."""
        return self.base_dir / "raw" / account_name

    def get_processing_dir(self, account_name: str) -> Path:
        """Return data/processing/{account_name}/ path."""
        return self.base_dir / "processing" / account_name

    def get_processed_dir(self, account_name: str) -> Path:
        """Return data/processed/{account_name}/ path."""
        return self.base_dir / "processed" / account_name

    def get_failed_dir(self, account_name: str) -> Path:
        """Return data/failed/{account_name}/ path."""
        return self.base_dir / "failed" / account_name

    def get_parsed_dir(self, account_name: str) -> Path:
        """Return data/parsed/{account_name}/ path."""
        return self.base_dir / "parsed" / account_name
