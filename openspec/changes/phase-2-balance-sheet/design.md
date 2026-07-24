# Technical Design: Phase 2 — Balance Sheet Construction

## Architecture Overview

Phase 2 adds data entry capabilities while maintaining extensibility for future parsers.

```
┌─────────────────────────────────────────────────────────┐
│                      CLI Layer                          │
│  minifi add-asset │ minifi list-assets │ minifi snapshot │
└─────────────────────────────────────────────────────────┘
                              │
                              ▼
┌─────────────────────────────────────────────────────────┐
│                    Write Layer                          │
│  ┌─────────────┐  ┌─────────────┐  ┌─────────────┐    │
│  │  Dedup      │  │  Audit      │  │  Validation │    │
│  │  (hash)     │  │  Trail      │  │  (Pydantic) │    │
│  └─────────────┘  └─────────────┘  └─────────────┘    │
└─────────────────────────────────────────────────────────┘
                              │
                              ▼
┌─────────────────────────────────────────────────────────┐
│                  Data Layer (Phase 1)                   │
│  ┌─────────────────────────────────────────────────┐   │
│  │           SQLAlchemy + SQLite                    │   │
│  └─────────────────────────────────────────────────┘   │
└─────────────────────────────────────────────────────────┘
                              │
                              ▼ (Future)
┌─────────────────────────────────────────────────────────┐
│               Parser Architecture (Ready)              │
│  ┌─────────────┐  ┌─────────────┐  ┌─────────────┐    │
│  │   CSV       │  │   PDF       │  │   IBKR API  │    │
│  │  (Future)   │  │  (Future)   │  │  (Future)   │    │
│  └─────────────┘  └─────────────┘  └─────────────┘    │
└─────────────────────────────────────────────────────────┘
```

## Key Components

### 1. Manual Input CLI (`src/cli/add_asset.py`)

Interactive CLI for adding assets manually:

```python
import click
from datetime import datetime
from src.core.db import get_session, init_db
from src.core.models import Asset, AssetSnapshot
from src.core.schemas import AccountConfig

@click.command()
@click.option('--account', required=True, help='Account ID')
@click.option('--name', required=True, help='Asset name')
@click.option('--type', required=True, help='Asset type (cash, brokerage, etc)')
@click.option('--currency', required=True, help='Currency code (CNY, GBP, USD)')
@click.option('--value', type=float, required=True, help='Market value')
@click.option('--confidence', default='estimated', help='Confidence level')
def add_asset(account, name, type, currency, value, confidence):
    """Add an asset balance manually."""
    with get_session() as session:
        # Create or update asset
        asset = Asset(
            id=f"{account}_{type}_{name}",
            account_id=account,
            asset_type=type,
            name=name,
            currency=currency,
            market_value=value,
            confidence=confidence,
            last_updated=datetime.now().isoformat(),
        )
        session.merge(asset)
        
        # Create snapshot
        snapshot = AssetSnapshot(
            asset_id=asset.id,
            date=datetime.now().strftime("%Y-%m-%d"),
            market_value=value,
            currency=currency,
            confidence=confidence,
        )
        session.add(snapshot)
```

### 2. Write Layer (`src/core/write_layer.py`)

Unified write with deduplication:

```python
from hashlib import sha256
from datetime import datetime
from typing import Optional
from src.core.models import Asset, AssetSnapshot, Document, SourceRecord
from src.core.db import get_session

class WriteLayer:
    @staticmethod
    def write_asset_snapshot(
        account_id: str,
        asset_type: str,
        name: str,
        currency: str,
        value: float,
        confidence: str = "estimated",
        source_file: Optional[str] = None,
    ) -> str:
        """Write asset snapshot with deduplication."""
        asset_id = f"{account_id}_{asset_type}_{name}"
        
        with get_session() as session:
            # Upsert asset
            asset = session.get(Asset, asset_id)
            if asset:
                asset.market_value = value
                asset.confidence = confidence
                asset.last_updated = datetime.now().isoformat()
            else:
                asset = Asset(
                    id=asset_id,
                    account_id=account_id,
                    asset_type=asset_type,
                    name=name,
                    currency=currency,
                    market_value=value,
                    confidence=confidence,
                    last_updated=datetime.now().isoformat(),
                    source_file=source_file,
                )
                session.add(asset)
            
            # Create snapshot
            date_str = datetime.now().strftime("%Y-%m-%d")
            file_hash = None
            if source_file:
                file_hash = WriteLayer._hash_file(source_file)
            
            snapshot = AssetSnapshot(
                asset_id=asset_id,
                date=date_str,
                market_value=value,
                currency=currency,
                confidence=confidence,
                source_file=source_file,
                source_file_hash=file_hash,
            )
            session.add(snapshot)
            
            return snapshot.id
    
    @staticmethod
    def _hash_file(file_path: str) -> str:
        """Calculate SHA256 hash of file."""
        import hashlib
        with open(file_path, "rb") as f:
            return sha256(f.read()).hexdigest()
```

### 3. Parser Architecture (Ready for Future)

Base classes are already in place from Phase 1:
- `IngestorBase` — abstract class for all parsers
- `IngestorRegistry` — registration system
- `ParsedRecord` — output dataclass

Future parsers will:
1. Inherit from `IngestorBase`
2. Register via `IngestorRegistry.register()`
3. Implement `detect()` and `parse()` methods

### 4. File Detector (Placeholder)

```python
# src/plugins/ingestors/detector.py
from pathlib import Path
from typing import Optional

class FileDetector:
    @staticmethod
    def detect(file_path: Path) -> Optional[str]:
        """Detect file format and return parser_id.
        
        Phase 2: Returns None (manual input only)
        Future: Will detect CSV, PDF, XML formats
        """
        suffix = file_path.suffix.lower()
        
        # Future implementations:
        # if suffix == ".csv":
        #     return cls._detect_csv_parser(file_path)
        # if suffix == ".pdf":
        #     return cls._detect_pdf_parser(file_path)
        # if suffix == ".xml":
        #     return "ibkr_flex"
        
        return None
```

## Data Flow

### Manual Input Flow
```
User runs: minifi add-asset --account acct_cmb --name "Main" --type cash --currency CNY --value 100000
  → Validate account exists in accounts.yaml
  → Create/Update Asset record
  → Create AssetSnapshot with today's date
  → Print confirmation
```

### Future Parser Flow (Not Implemented Yet)
```
User runs: minifi import --file raw/barclays/jan.csv
  → FileDetector.detect(file_path) → returns parser_id
  → IngestorRegistry.get(parser_id).parse(file_path) → list[ParsedRecord]
  → WriteLayer.write_source_records(records)
  → WriteLayer.write_snapshots_from_records(records)
```

## CLI Commands

### Phase 2 (Implemented)
- `minifi add-asset` — Add/update asset balance manually
- `minifi list-assets [account]` — List assets for an account
- `minifi snapshot [date]` — Take/preview snapshot
- `minifi balances` — Show all current balances

### Future (Placeholder)
- `minifi import --file <path>` — Import from file
- `minifi import --account <id>` — Import all files for account

## Account Parser Field

Each account in `accounts.yaml` has an `ingest.parser` field:

```yaml
- id: acct_barclays
  name: Barclays Current Account
  ingest:
    method: document
    parser: csv_generic  # Ready for future parser
```

This field is:
- **Stored in config**: Ready for when parsers are implemented
- **Validated by doctor**: Ensures parser_id references are valid
- **Ignored in Phase 2**: Manual input doesn't use parser

## Tests

### Unit Tests
- `test_add_asset.py` — Test manual asset creation
- `test_write_layer.py` — Test deduplication and snapshot creation
- `test_file_detector.py` — Test detector returns None for all files

### Integration Tests
- `test_manual_pipeline.py` — Test full manual input flow

## Dependencies

No new dependencies. Uses existing Phase 1 infrastructure.
