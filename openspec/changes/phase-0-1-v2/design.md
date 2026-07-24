# Technical Design: Phase 0-1 v2

## Architecture Overview

miniFi follows a pluggable architecture with four extension points:
1. **Assets** - Data models for different asset types
2. **Ingestors** - Parsers for different data sources
3. **Analyzers** - Health dimension analyzers
4. **Reporters** - Report generation (not in Phase 0-1)

```
┌─────────────────────────────────────────────────────────┐
│                      CLI Layer                          │
│  minifi doctor │ minifi analyze │ minifi report          │
└─────────────────────────────────────────────────────────┘
                              │
                              ▼
┌─────────────────────────────────────────────────────────┐
│                    Core Layer                           │
│  ┌─────────────┐  ┌─────────────┐  ┌─────────────┐    │
│  │   Config    │  │   Rules     │  │   Health    │    │
│  │   Loader    │  │   Engine    │  │   Score     │    │
│  └─────────────┘  └─────────────┘  └─────────────┘    │
└─────────────────────────────────────────────────────────┘
                              │
                              ▼
┌─────────────────────────────────────────────────────────┐
│                  Plugin Layer                           │
│  ┌─────────────┐  ┌─────────────┐  ┌─────────────┐    │
│  │   Assets    │  │  Ingestors  │  │  Analyzers  │    │
│  │   Registry  │  │  Registry   │  │  Registry   │    │
│  └─────────────┘  └─────────────┘  └─────────────┘    │
└─────────────────────────────────────────────────────────┘
                              │
                              ▼
┌─────────────────────────────────────────────────────────┐
│                  Data Layer                             │
│  ┌─────────────────────────────────────────────────┐   │
│  │           SQLAlchemy + SQLite                    │   │
│  └─────────────────────────────────────────────────┘   │
└─────────────────────────────────────────────────────────┘
```

## Project Structure

```
miniFi/
├── src/
│   ├── __init__.py
│   ├── main.py                     # CLI re-export
│   ├── cli/
│   │   ├── __init__.py
│   │   ├── main.py                 # Click CLI entry point
│   │   └── doctor.py              # Doctor command
│   ├── core/
│   │   ├── __init__.py
│   │   ├── models.py              # SQLAlchemy models
│   │   ├── db.py                  # Database connection
│   │   ├── config.py              # YAML config loading
│   │   ├── schemas.py            # Pydantic v2 models
│   │   ├── rule_engine.py         # Rule engine
│   │   ├── snapshot.py            # FinancialSnapshot
│   │   ├── health_score.py        # Composite health score
│   │   └── migration.py           # Alembic helpers
│   └── plugins/
│       ├── __init__.py
│       ├── assets/
│       │   ├── __init__.py
│       │   └── base.py           # AssetBase
│       ├── ingestors/
│       │   ├── __init__.py
│       │   ├── base.py           # IngestorBase
│       │   └── registry.py       # IngestorRegistry
│       ├── analyzers/
│       │   ├── __init__.py
│       │   └── base.py           # AnalyzerBase
│       └── reporters/
│           ├── __init__.py
│           └── base.py           # ReporterBase
├── tests/
│   ├── conftest.py
│   ├── unit/
│   │   ├── test_models.py
│   │   ├── test_db.py
│   │   ├── test_config.py
│   │   ├── test_schemas.py
│   │   ├── test_rule_engine.py
│   │   ├── test_health_score.py
│   │   └── test_doctor.py
│   └── integration/
│       └── test_pipeline.py
├── config/
│   ├── accounts.yaml
│   ├── rules.yaml
│   ├── reports.yaml
│   └── settings.yaml
├── alembic/
│   ├── env.py
│   └── versions/
├── alembic.ini
├── pyproject.toml
├── requirements.txt
└── requirements-dev.txt
```

## Key Components

### 1. Database Models (`src/core/models.py`)

```python
from sqlalchemy import Column, String, Float, Text, ForeignKey, UniqueConstraint
from sqlalchemy.orm import relationship, DeclarativeBase

class Base(DeclarativeBase):
    pass

class Account(Base):
    __tablename__ = "accounts"
    id = Column(String, primary_key=True)
    name = Column(String, nullable=False)
    institution = Column(String)
    country = Column(String)
    account_type = Column(String, nullable=False)  # current, savings, brokerage, etc.
    currency = Column(String, nullable=False)
    domain = Column(String)
    role = Column(String)
    asset_type = Column(String, nullable=False)
    owner = Column(String, default="wei")
    created_at = Column(String, nullable=False)
    updated_at = Column(String)
    assets = relationship("Asset", back_populates="account")

class Asset(Base):
    __tablename__ = "assets"
    id = Column(String, primary_key=True)
    account_id = Column(String, ForeignKey("accounts.id"), nullable=False)
    asset_type = Column(String, nullable=False)
    name = Column(String, nullable=False)
    currency = Column(String, nullable=False)
    country = Column(String)
    domain = Column(String)
    liquidity_tier = Column(String)
    quantity = Column(Float, default=1.0)
    unit_price = Column(Float)
    market_value = Column(Float)
    confidence = Column(String, default="confirmed")
    last_updated = Column(String)
    source_file = Column(String)
    attributes = Column(Text, default="{}")
    account = relationship("Account", back_populates="assets")
    snapshots = relationship("AssetSnapshot", back_populates="asset")
    __table_args__ = (UniqueConstraint("account_id", "asset_type", "name"),)
```

### 2. Plugin Registry (`src/core/registry.py`)

```python
from typing import Dict, Type, Any

class PluginRegistry:
    _assets: Dict[str, Type] = {}
    _analyzers: Dict[str, Type] = {}
    _reporters: Dict[str, Type] = {}

    @classmethod
    def register_asset(cls, asset_class: Type) -> None:
        asset_type_id = getattr(asset_class, "asset_type_id", None)
        if not asset_type_id:
            raise ValueError(f"{asset_class.__name__} must define asset_type_id")
        cls._assets[asset_type_id] = asset_class

    @classmethod
    def get_asset_class(cls, asset_type_id: str) -> Type:
        if asset_type_id not in cls._assets:
            raise KeyError(f"Asset type '{asset_type_id}' not registered")
        return cls._assets[asset_type_id]

    @classmethod
    def clear(cls) -> None:
        """Clear all registrations (for testing)"""
        cls._assets.clear()
        cls._analyzers.clear()
        cls._reporters.clear()
```

### 3. Rule Engine (`src/core/rule_engine.py`)

```python
from dataclasses import dataclass
from typing import Any, Dict, Optional

@dataclass
class RuleDefinition:
    rule_id: str
    rule_type: str
    default_value: Any
    unit: str
    scope: str
    description: str
    related_analyzer: str

class RuleEngine:
    def __init__(self):
        self._rules: Dict[str, RuleDefinition] = {}
        self._overrides: Dict[str, Dict[str, Any]] = {}  # account_id -> {rule_id: value}

    def _get_nested_value(self, data: dict, path: str) -> Any:
        """Support dot notation for nested YAML paths"""
        parts = path.split(".")
        current = data
        for part in parts:
            if isinstance(current, dict) and part in current:
                current = current[part]
            else:
                return None
        return current

    def get(self, rule_id: str, account_id: Optional[str] = None) -> Any:
        if rule_id not in self._rules:
            raise ValueError(f"Unknown rule_id: {rule_id}")
        rule = self._rules[rule_id]
        if account_id and account_id in self._overrides:
            override = self._get_nested_value(self._overrides[account_id], rule_id)
            if override is not None:
                return override
        return rule.default_value
```

### 4. Health Score (`src/core/health_score.py`)

```python
from dataclasses import dataclass
from typing import List, Optional

@dataclass
class DimensionScore:
    name: str
    score: float
    status: str  # green/yellow/red
    confidence: str  # high/medium/low
    message: str

class HealthScoreCalculator:
    CONFIDENCE_MULTIPLIERS = {"high": 1.0, "medium": 0.8, "low": 0.5}

    def __init__(self, weights: dict):
        self._weights = weights

    def calculate(self, dimensions: List[DimensionScore]) -> dict:
        if not dimensions:
            return {"total_score": 0, "overall_status": "unknown", "overall_confidence": "low"}

        total_score = 0
        total_weight = 0
        for dim in dimensions:
            weight = self._weights.get(dim.name, {}).get("weight", 0)
            multiplier = self.CONFIDENCE_MULTIPLIERS.get(dim.confidence, 0.5)
            adjusted_score = dim.score * multiplier
            total_score += adjusted_score * weight
            total_weight += weight

        final_score = total_score / total_weight if total_weight > 0 else 0
        overall_status = self._get_status(final_score)
        overall_confidence = self._get_overall_confidence(dimensions)

        return {
            "total_score": round(final_score, 1),
            "overall_status": overall_status,
            "overall_confidence": overall_confidence,
        }
```

### 5. Config Loading (`src/core/config.py`)

```python
import yaml
from pathlib import Path
from .schemas import AccountsConfig, RulesConfig, ReportsConfig, SettingsConfig

def get_project_root() -> Path:
    return Path(__file__).parent.parent.parent

def load_accounts_config(config_dir: Path = None) -> AccountsConfig:
    if config_dir is None:
        config_dir = get_project_root() / "config"
    with open(config_dir / "accounts.yaml") as f:
        data = yaml.safe_load(f)
    return AccountsConfig.model_validate(data)
```

## Data Flow

```
1. CLI (minifi doctor)
   └── Load configs (accounts.yaml, rules.yaml, etc.)
       └── Validate references
           └── Print results

2. CLI (minifi analyze)
   └── Load configs
       └── Init DB
           └── Load accounts and assets
               └── Create FinancialSnapshot
                   └── Run analyzers
                       └── Calculate health score
                           └── Generate report
```

## Dependencies

### Production
- sqlalchemy >= 2.0
- alembic >= 1.12
- pydantic >= 2.0
- pyyaml >= 6.0
- click >= 8.0

### Development
- pytest >= 7.0
- pytest-cov
- ruff
- mypy
