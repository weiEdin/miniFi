# Phase 8: Data Pipeline - Design

## Overview

This design document specifies the implementation details for Phase 8: Data Pipeline Completion. The goal is to enable real data ingestion into the miniFi system.

## Architecture

```
┌─────────────────────────────────────────────────────────┐
│                    CLI Layer                             │
│  minifi fx update │ minifi sync │ minifi import          │
└─────────────────────────────────────────────────────────┘
                           │
                           ▼
┌─────────────────────────────────────────────────────────┐
│                   Core Engine                            │
│  FxRateFetcher │ ConfigSync │ CsvParser │ FileDetector   │
└─────────────────────────────────────────────────────────┘
                           │
                           ▼
┌─────────────────────────────────────────────────────────┐
│                  Data Layer                              │
│  WriteLayer │ Database (SQLite) │ File System            │
└─────────────────────────────────────────────────────────┘
```

## Component Design

### 1. FxRateFetcher (`src/core/fx/fetcher.py`)

**Purpose:** Fetch and cache exchange rates from Frankfurter API.

**Interface:**
```python
class FxRateFetcher:
    def fetch_rates(self, date: str, base: str = "EUR") -> dict[str, float]:
        """Fetch rates for a specific date from Frankfurter API."""
        
    def get_rate(self, date: str, from_ccy: str, to_ccy: str) -> float | None:
        """Get cached rate, fetching if needed. Falls back to previous trading day."""
        
    def update_cache(self, start_date: str, end_date: str) -> int:
        """Batch fetch and cache rates for date range. Returns count of new rates."""
```

**API Details:**
- Base URL: `https://api.frankfurter.dev/{date}`
- Supported currencies: GBP, CNY, USD, EUR
- Fallback: If rate not available for requested date, try previous trading day (up to 5 days back)
- Caching: Store in `fx_rates` table with unique constraint (date, from_currency, to_currency)

**Rate Convention:**
- All rates stored as EUR→{target} (Frankfurter base is EUR)
- Conversion: `amount_CNY = amount_GBP * (rate_GBP / rate_CNY)`
- Cross-rate calculation handled by `FxRateService` wrapper

### 2. ConfigSync (`src/core/sync/config_sync.py`)

**Purpose:** Synchronize accounts.yaml configuration into the accounts database table.

**Interface:**
```python
class ConfigSync:
    def sync_accounts(self) -> SyncResult:
        """Upsert all accounts from YAML to database."""
        
    def get_sync_status(self) -> dict[str, Any]:
        """Return sync status (last sync time, account count, differences)."""
```

**Sync Logic:**
1. Load accounts.yaml via `load_accounts_config()`
2. For each account in YAML:
   - If account_id exists in DB: update name, institution, country, rules
   - If account_id doesn't exist: insert new account
3. Accounts in DB but not in YAML: mark as inactive (don't delete)
4. Return SyncResult with counts (created, updated, unchanged)

### 3. CsvParser (`src/plugins/ingestors/csv_parser.py`)

**Purpose:** Parse generic CSV bank statements into SourceRecord objects.

**Interface:**
```python
class CsvParser(IngestorBase):
    def detect(self, file_path: str) -> bool:
        """Return True if file is a CSV with recognizable headers."""
        
    def parse(self, file_path: str) -> list[SourceRecord]:
        """Parse CSV file and return list of source records."""
```

**CSV Format Support:**
- Auto-detect date column (common formats: YYYY-MM-DD, DD/MM/YYYY, MM/DD/YYYY)
- Auto-detect amount column (positive/negative, credit/debit)
- Auto-detect description/narrative column
- Skip header rows and metadata
- Handle multiple encodings (UTF-8, GBK, ISO-8859-1)

**Output Format:**
```python
SourceRecord(
    id=uuid4().hex,
    document_id=doc_id,
    source_type="csv_transaction",
    raw_json=json.dumps({
        "date": "2024-01-15",
        "description": "Amazon UK",
        "amount": -45.99,
        "currency": "GBP",
        "balance": 1234.56
    }),
    confidence=0.9,
    review_status="pending"
)
```

### 4. FileDetector (`src/plugins/ingestors/detector.py`)

**Purpose:** Detect file format and select appropriate parser.

**Interface:**
```python
class FileDetector:
    def detect(self, file_path: str) -> str | None:
        """Return parser name if file format is recognized, None otherwise."""
        
    def detect_batch(self, dir_path: str) -> dict[str, str]:
        """Detect format for all files in directory."""
```

**Detection Logic:**
1. Check file extension (.csv, .pdf, .xml)
2. For CSV: peek at first 10 lines, check for date/amount patterns
3. For PDF: check if text-based (pdfplumber) or scanned (OCR needed)
4. For XML: check for IBKR Flex Query signature
5. Return parser name or None if unknown

### 5. Data Directory Structure (`src/core/data/paths.py`)

**Purpose:** Create and manage the data directory structure.

**Interface:**
```python
class DataPaths:
    def __init__(self, base_dir: str = "data"):
        self.base_dir = Path(base_dir)
        
    def ensure_structure(self, account_names: list[str]) -> None:
        """Create all required directories for given accounts."""
        
    def get_raw_dir(self, account_name: str) -> Path:
        """Return data/raw/{account_name}/ path."""
        
    def get_processing_dir(self, account_name: str) -> Path:
        """Return data/processing/{account_name}/ path."""
        
    def get_processed_dir(self, account_name: str) -> Path:
        """Return data/processed/{account_name}/ path."""
        
    def get_failed_dir(self, account_name: str) -> Path:
        """Return data/failed/{account_name}/ path."""
        
    def get_parsed_dir(self, account_name: str) -> Path:
        """Return data/parsed/{account_name}/ path."""
```

### 6. Enhanced Import (`src/cli/import_cmd.py`)

**Purpose:** Enhanced import command with auto-detect and retry-failed.

**New Features:**
- Auto-detect files in `data/raw/` without requiring `--dir`
- `--retry-failed` flag to reprocess files in `data/failed/`
- `--account` flag to filter by specific account
- Progress reporting during import

## File Structure

```
src/core/
├── fx/
│   ├── __init__.py
│   └── fetcher.py          # FxRateFetcher
├── sync/
│   ├── __init__.py
│   └── config_sync.py      # ConfigSync
├── data/
│   ├── __init__.py
│   └── paths.py            # DataPaths
src/plugins/ingestors/
├── csv_parser.py           # CsvParser
└── detector.py             # FileDetector (update existing)
src/cli/
└── import_cmd.py           # Enhanced import command
tests/
├── test_fx_fetcher.py
├── test_config_sync.py
├── test_csv_parser.py
├── test_file_detector.py
├── test_data_paths.py
└── test_import_cmd.py
```

## Dependencies

Add to `pyproject.toml`:
```toml
dependencies = [
    "requests>=2.31.0",    # For Frankfurter API
    "chardet>=5.0.0",      # For CSV encoding detection
]
```

## Testing Strategy

- Unit tests for each component with mocked external dependencies
- Integration tests for the import pipeline
- Test FX fetcher with mocked API responses
- Test CSV parser with sample bank statement files
- Test file detector with various file formats
- Test directory creation and file movement

## Migration

No schema changes needed. Existing tables (accounts, fx_rates, source_records) already support this functionality.