# Technical Design: Phase 6 — Historical Data Backfill

## Key Components

### 1. Batch Import Runner (`src/core/backfill/batch_import.py`)

```python
class BatchImportRunner:
    def import_directory(self, directory: Path) -> ImportResult:
        """Process all files in directory recursively."""
        results = []
        for file_path in directory.rglob("*"):
            if file_path.is_file():
                result = self._import_file(file_path)
                results.append(result)
        return ImportResult汇总(results)

    def _import_file(self, file_path: Path) -> FileResult:
        """Detect format and import single file."""
        parser_id = FileDetector.detect(file_path)
        if not parser_id:
            return FileResult.skipped(file_path, "Unknown format")
        # Use WriteLayer to persist
```

### 2. Net Worth Curves (`src/core/backfill/curves.py`)

```python
class NetWorthCurves:
    def generate(self, start_date: str, end_date: str) -> list[dict]:
        """Generate daily net worth time series."""
        # Query snapshots grouped by date
        # Convert all to CNY using FxRate
        # Return [{date, total_cny, by_domain: {...}}]

    def monthly_points(self, data: list[dict]) -> list[dict]:
        """Extract month-end points from daily data."""
```

### 3. Trend Analysis (`src/core/backfill/trends.py`)

```python
class TrendAnalyzer:
    def analyze(self, monthly_data: list[dict]) -> dict:
        """Analyze trends in net worth data."""
        return {
            "period": f"{start} to {end}",
            "start_value": first["total_cny"],
            "end_value": last["total_cny"],
            "change_pct": change_pct,
            "max_drawdown": self._max_drawdown(monthly_data),
            "milestones": self._find_milestones(monthly_data),
        }
```

### 4. CLI Commands

```bash
minifi import --dir raw/barclays/2025/
# Batch import all files in directory

minifi trend --start 2024-01-01 --end 2026-07-01
# Show net worth trend
```

## Tests

- `test_batch_import.py` — Directory scanning, file processing
- `test_net_worth_curves.py` — Time series generation
- `test_trend_analysis.py` — Trend calculations
- `test_backfill_cli.py` — CLI output
- `test_backfill_pipeline.py` — Integration test

## Dependencies

No new dependencies. Reuses Phase 2 parsers and write layer.
