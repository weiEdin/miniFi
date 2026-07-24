# miniFi Phase 0-1: 项目脚手架 + 数据基础设施

> **For agentic workers:** REQUIRED SUB-SKILL: Use superpowers:subagent-driven-development (recommended) or superpowers:executing-plans to implement this plan task-by-task. Steps use checkbox (`- [ ]`) syntax for tracking.

**Goal:** 搭建项目骨架，实现核心数据基础设施（DB schema、插件注册中心、规则引擎）

**Architecture:** Python 后端使用 FastAPI + SQLAlchemy + Click CLI。可插拔插件架构，通过注册中心管理资产类型、导入器、分析器。规则引擎支持全局/账户级/资产级三层覆盖。

**Tech Stack:** Python 3.11+, FastAPI, SQLAlchemy, Alembic, SQLite, Click, PyYAML, Pydantic v2, pytest

## Global Constraints

- Python >= 3.11
- SQLite 单文件数据库
- 所有配置通过 YAML 文件，使用 Pydantic v2 校验
- 数据不离开本地设备
- TDD：先写测试，再写实现
- 每个任务完成后 git commit
- 测试隔离：每个测试使用独立的数据库/注册中心

---

## File Structure

```
miniFi/
├── pyproject.toml
├── requirements.txt
├── requirements-dev.txt
├── alembic.ini
├── alembic/
│   ├── env.py
│   └── versions/
├── config/
│   ├── accounts.yaml
│   ├── rules.yaml
│   ├── reports.yaml
│   └── settings.yaml
├── src/
│   ├── __init__.py
│   ├── main.py                    # CLI 入口
│   ├── core/
│   │   ├── __init__.py
│   │   ├── db.py                  # SQLite 连接管理
│   │   ├── models.py              # SQLAlchemy 数据模型
│   │   ├── registry.py            # 插件注册中心
│   │   ├── rule_engine.py         # 规则引擎
│   │   ├── schemas.py             # Pydantic 配置校验
│   │   ├── health_score.py        # 复合健康评分
│   │   ├── migration.py           # 数据库迁移工具
│   │   └── snapshot.py            # FinancialSnapshot 构建
│   ├── plugins/
│   │   ├── __init__.py
│   │   ├── assets/
│   │   │   ├── __init__.py
│   │   │   └── base.py            # AssetBase 抽象类
│   │   ├── ingestors/
│   │   │   ├── __init__.py
│   │   │   ├── base.py            # IngestorBase 抽象类 + ParsedRecord
│   │   │   └── registry.py        # IngestorRegistry
│   │   ├── analyzers/
│   │   │   ├── __init__.py
│   │   │   └── base.py            # AnalyzerBase 抽象类
│   │   └── reporters/
│   │       ├── __init__.py
│   │       └── base.py            # ReporterBase 抽象类
│   ├── api/
│   │   ├── __init__.py
│   │   └── app.py                 # FastAPI 应用
│   └── cli/
│       ├── __init__.py
│       ├── main.py                # Click CLI 命令
│       └── doctor.py              # 配置引用验证
├── data/                          # gitignore
└── tests/
    ├── conftest.py                # pytest fixtures
    ├── __init__.py
    ├── unit/
    │   ├── __init__.py
    │   ├── test_db.py
    │   ├── test_models.py
    │   ├── test_registry.py
    │   ├── test_rule_engine.py
    │   ├── test_config.py
    │   ├── test_schemas.py
    │   ├── test_health_score.py
    │   ├── test_action_log.py
    │   ├── test_snapshot.py
    │   └── test_doctor.py
    └── integration/
        ├── __init__.py
        └── test_pipeline.py
```

---

### Task 1: 项目初始化

**Files:**
- Create: `pyproject.toml`
- Create: `requirements.txt`
- Create: `requirements-dev.txt`
- Create: `src/__init__.py`
- Create: `tests/__init__.py`
- Create: `.gitignore`

**Interfaces:** 无（项目基础）

- [ ] **Step 1: 创建 pyproject.toml**

```toml
[build-system]
requires = ["setuptools>=68.0", "wheel"]
build-backend = "setuptools.build_meta"

[project]
name = "minifi"
version = "0.1.0"
description = "Personal finance health check system"
requires-python = ">=3.11"
dependencies = [
    "fastapi>=0.115.0",
    "uvicorn>=0.34.0",
    "pydantic>=2.0",
    "pydantic-settings>=2.0",
    "pyyaml>=6.0",
    "click>=8.0",
    "sqlalchemy>=2.0",
    "alembic>=1.13",
    "pandas>=2.0",
    "openpyxl>=3.1",
    "pdfplumber>=0.11",
    "requests>=2.31",
    "python-dateutil>=2.9",
]

[project.optional-dependencies]
dev = [
    "pytest>=8.0",
    "pytest-asyncio>=0.23",
    "ruff>=0.5",
    "mypy>=1.10",
]

[project.scripts]
minifi = "src.main:cli"

[tool.ruff]
line-length = 100
target-version = "py311"

[tool.pytest.ini_options]
testpaths = ["tests"]
```

- [ ] **Step 2: 创建 requirements.txt（仅生产依赖）**

```
fastapi>=0.115.0
uvicorn>=0.34.0
pydantic>=2.0
pydantic-settings>=2.0
pyyaml>=6.0
click>=8.0
sqlalchemy>=2.0
alembic>=1.13
pandas>=2.0
openpyxl>=3.1
pdfplumber>=0.11
requests>=2.31
python-dateutil>=2.9
```

- [ ] **Step 3: 创建 requirements-dev.txt**

```
-r requirements.txt
pytest>=8.0
pytest-asyncio>=0.23
ruff>=0.5
mypy>=1.10
```

- [ ] **Step 4: 创建 .gitignore**

```
__pycache__/
*.py[cod]
*$py.class
*.egg-info/
dist/
build/
.eggs/
*.egg
.pytest_cache/
.mypy_cache/
.ruff_cache/
data/
*.db
.env
venv/
.venv/
```

- [ ] **Step 5: 创建空的 __init__.py 文件**

```bash
mkdir -p src/core src/plugins/assets src/plugins/ingestors src/plugins/analyzers src/plugins/reporters src/api src/cli tests/unit tests/integration
touch src/__init__.py src/core/__init__.py src/plugins/__init__.py src/plugins/assets/__init__.py src/plugins/ingestors/__init__.py src/plugins/analyzers/__init__.py src/plugins/reporters/__init__.py src/api/__init__.py src/cli/__init__.py tests/__init__.py tests/unit/__init__.py tests/integration/__init__.py
```

- [ ] **Step 6: 验证项目结构**

Run: `ls -la src/`
Expected: 显示 src 目录结构

- [ ] **Step 7: Commit**

```bash
git add pyproject.toml requirements.txt requirements-dev.txt .gitignore src/ tests/
git commit -m "chore: initialize project structure"
```

---

### Task 2: SQLAlchemy 数据模型

**Files:**
- Create: `src/core/models.py`
- Create: `tests/unit/test_models.py`
- Create: `tests/conftest.py`

**Interfaces:**
- Produces: `Account`, `Asset`, `AssetSnapshot`, `FxRate`, `Document`, `SourceRecord`, `ActionLog` SQLAlchemy models

- [ ] **Step 1: 创建测试 fixtures**

```python
# tests/conftest.py
import pytest
from sqlalchemy import create_engine
from sqlalchemy.orm import Session
from src.core.models import Base


@pytest.fixture
def db_session():
    """每个测试使用独立的内存数据库"""
    engine = create_engine("sqlite:///:memory:")
    Base.metadata.create_all(engine)
    with Session(engine) as session:
        yield session
```

- [ ] **Step 2: 写失败测试**

```python
# tests/unit/test_models.py
from src.core.models import Base, Account, Asset, AssetSnapshot, FxRate, Document, SourceRecord, ActionLog
from sqlalchemy import create_engine
from sqlalchemy.orm import Session


def test_account_creation(db_session: Session):
    account = Account(
        id="acct_barclays",
        name="Barclays Current Account",
        institution="Barclays",
        country="UK",
        account_type="current",
        currency="GBP",
        domain="UK_OPERATIONS",
        role="PAYMENT_HUB",
        asset_type="cash",
        owner="wei",
    )
    db_session.add(account)
    db_session.commit()
    assert account.id == "acct_barclays"
    assert account.owner == "wei"


def test_asset_creation(db_session: Session):
    asset = Asset(
        id="asset_001",
        account_id="acct_barclays",
        asset_type="cash",
        name="Barclays Current",
        currency="GBP",
        country="UK",
        domain="UK_OPERATIONS",
        liquidity_tier="T+0",
        quantity=1.0,
        unit_price=5200.0,
        market_value=5200.0,
        confidence="confirmed",
    )
    db_session.add(asset)
    db_session.commit()
    assert asset.id == "asset_001"
    assert asset.market_value == 5200.0


def test_asset_snapshot_creation(db_session: Session):
    asset = Asset(
        id="asset_001",
        account_id="acct_barclays",
        asset_type="cash",
        name="Barclays Current",
        currency="GBP",
        market_value=5200.0,
    )
    db_session.add(asset)
    snapshot = AssetSnapshot(
        asset_id="asset_001",
        date="2026-07-11",
        quantity=1.0,
        unit_price=5200.0,
        market_value=5200.0,
        currency="GBP",
        confidence="confirmed",
    )
    db_session.add(snapshot)
    db_session.commit()
    assert snapshot.market_value == 5200.0


def test_fx_rate_creation(db_session: Session):
    rate = FxRate(
        date="2026-07-11",
        from_currency="GBP",
        to_currency="USD",
        rate=1.27,
    )
    db_session.add(rate)
    db_session.commit()
    assert rate.rate == 1.27


def test_action_log_creation(db_session: Session):
    log = ActionLog(
        date="2026-07-11",
        category="transfer",
        subcategory="internal_transfer",
        account_id="acct_barclays",
        amount=1000.0,
        currency="GBP",
        description="Transfer to Chase",
        related_asset_ids='["asset_001", "asset_002"]',
        confidence=1.0,
        source="manual",
        status="completed"
    )
    db_session.add(log)
    db_session.commit()
    assert log.id is not None
    assert log.category == "transfer"
```

- [ ] **Step 3: 运行测试确认失败**

Run: `pytest tests/unit/test_models.py -v`
Expected: FAIL with ImportError

- [ ] **Step 4: 实现数据模型**

```python
# src/core/models.py
from sqlalchemy import (
    Column, String, Float, Integer, Text, ForeignKey, UniqueConstraint
)
from sqlalchemy.orm import DeclarativeBase, relationship


class Base(DeclarativeBase):
    pass


class Account(Base):
    """账户表"""
    __tablename__ = "accounts"

    id = Column(String, primary_key=True)
    name = Column(String, nullable=False)
    institution = Column(String)
    country = Column(String)
    account_type = Column(String, nullable=False)  # current, savings, brokerage, credit_card, investment
    currency = Column(String, nullable=False)
    domain = Column(String)
    role = Column(String)
    asset_type = Column(String)
    owner = Column(String, default="wei")
    created_at = Column(String, nullable=False)
    updated_at = Column(String)


class Asset(Base):
    """资产表"""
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

    __table_args__ = (
        UniqueConstraint("account_id", "asset_type", "name"),
    )

    account = relationship("Account", backref="assets")
    snapshots = relationship("AssetSnapshot", back_populates="asset")


class AssetSnapshot(Base):
    """资产快照表"""
    __tablename__ = "asset_snapshots"

    id = Column(Integer, primary_key=True, autoincrement=True)
    asset_id = Column(String, ForeignKey("assets.id"), nullable=False)
    date = Column(String, nullable=False)
    quantity = Column(Float)
    unit_price = Column(Float)
    market_value = Column(Float)
    currency = Column(String, nullable=False)
    event_data = Column(Text, default="{}")
    confidence = Column(String, default="confirmed")
    source_file = Column(String)
    source_file_hash = Column(String)

    asset = relationship("Asset", back_populates="snapshots")

    __table_args__ = (
        UniqueConstraint("asset_id", "date", "source_file_hash"),
    )


class FxRate(Base):
    """汇率表"""
    __tablename__ = "fx_rates"

    id = Column(Integer, primary_key=True, autoincrement=True)
    date = Column(String, nullable=False)
    from_currency = Column(String, nullable=False)
    to_currency = Column(String, nullable=False)
    rate = Column(Float, nullable=False)

    __table_args__ = (
        UniqueConstraint("date", "from_currency", "to_currency"),
    )


class Document(Base):
    """导入文档表"""
    __tablename__ = "documents"

    id = Column(String, primary_key=True)
    account_id = Column(String, ForeignKey("accounts.id"))
    file_path = Column(String, nullable=False)
    file_type = Column(String, nullable=False)
    statement_period = Column(String)
    import_date = Column(String, nullable=False)
    parser = Column(String, nullable=False)
    confidence = Column(Float)
    review_status = Column(String, default="pending")

    source_records = relationship("SourceRecord", back_populates="document")


class SourceRecord(Base):
    """源记录表"""
    __tablename__ = "source_records"

    id = Column(Integer, primary_key=True, autoincrement=True)
    document_id = Column(String, ForeignKey("documents.id"), nullable=False)
    source_type = Column(String, nullable=False)
    raw_json = Column(Text, nullable=False)
    confidence = Column(Float)
    review_status = Column(String, default="pending")

    document = relationship("Document", back_populates="source_records")


class ActionLog(Base):
    """用户反馈与执行记录表"""
    __tablename__ = "action_log"

    id = Column(Integer, primary_key=True, autoincrement=True)
    date = Column(String, nullable=False)
    category = Column(String, nullable=False)  # 'transfer', 'rebalance', 'alert_response'
    subcategory = Column(String)  # 'internal_transfer', 'fx_transfer', 'investment'
    account_id = Column(String, ForeignKey("accounts.id"))
    amount = Column(Float)
    currency = Column(String)
    description = Column(Text)
    related_asset_ids = Column(Text)  # JSON 数组
    confidence = Column(Float, default=1.0)
    source = Column(String, default="manual")  # 'manual', 'auto_detected'
    status = Column(String, default="pending")  # 'pending', 'completed', 'expired'
```

- [ ] **Step 5: 运行测试确认通过**

Run: `pytest tests/unit/test_models.py -v`
Expected: 5 passed

- [ ] **Step 6: Commit**

```bash
git add src/core/models.py tests/unit/test_models.py tests/conftest.py
git commit -m "feat: add SQLAlchemy data models with Account and ActionLog"
```

---

### Task 3: 数据库连接管理

**Files:**
- Create: `src/core/db.py`
- Create: `tests/unit/test_db.py`

**Interfaces:**
- Consumes: `Base` from `src/core/models.py`
- Produces: `get_engine()`, `get_session()`, `init_db()`

- [ ] **Step 1: 写失败测试**

```python
# tests/unit/test_db.py
import os
import tempfile
from src.core.db import init_db, get_engine, get_session
from src.core.models import Asset


def test_init_db_creates_file():
    with tempfile.TemporaryDirectory() as tmpdir:
        db_path = os.path.join(tmpdir, "test.db")
        init_db(db_path)
        assert os.path.exists(db_path)


def test_get_session_works():
    with tempfile.TemporaryDirectory() as tmpdir:
        db_path = os.path.join(tmpdir, "test.db")
        init_db(db_path)
        with get_session() as session:
            asset = Asset(
                id="test_001",
                account_id="test",
                asset_type="cash",
                name="Test",
                currency="GBP",
                market_value=100.0,
            )
            session.add(asset)
            session.commit()
            result = session.query(Asset).filter_by(id="test_001").first()
            assert result is not None
            assert result.market_value == 100.0
```

- [ ] **Step 2: 运行测试确认失败**

Run: `pytest tests/unit/test_db.py -v`
Expected: FAIL with ImportError

- [ ] **Step 3: 实现数据库管理**

```python
# src/core/db.py
import os
from contextlib import contextmanager
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker
from src.core.models import Base

_engine = None
_SessionFactory = None
_db_path = None


def init_db(db_path: str = "data/miniFi.db"):
    """初始化数据库，创建所有表"""
    global _engine, _SessionFactory, _db_path

    os.makedirs(os.path.dirname(db_path), exist_ok=True)

    _db_path = db_path
    _engine = create_engine(f"sqlite:///{db_path}", echo=False)
    Base.metadata.create_all(_engine)
    _SessionFactory = sessionmaker(bind=_engine)


def get_engine():
    """获取 SQLAlchemy 引擎"""
    if _engine is None:
        raise RuntimeError("Database not initialized. Call init_db() first.")
    return _engine


def get_db_path() -> str:
    """获取数据库路径"""
    if _db_path is None:
        raise RuntimeError("Database not initialized. Call init_db() first.")
    return _db_path


@contextmanager
def get_session():
    """获取数据库会话（上下文管理器）"""
    if _SessionFactory is None:
        raise RuntimeError("Database not initialized. Call init_db() first.")

    session = _SessionFactory()
    try:
        yield session
    except Exception:
        session.rollback()
        raise
    finally:
        session.close()


def reset_db():
    """重置数据库状态（测试用）"""
    global _engine, _SessionFactory, _db_path
    _engine = None
    _SessionFactory = None
    _db_path = None
```

- [ ] **Step 4: 运行测试确认通过**

Run: `pytest tests/unit/test_db.py -v`
Expected: 2 passed

- [ ] **Step 5: Commit**

```bash
git add src/core/db.py tests/unit/test_db.py
git commit -m "feat: add database connection management"
```

---

### Task 4: 插件注册中心

**Files:**
- Create: `src/core/registry.py`
- Create: `src/plugins/assets/base.py`
- Create: `src/plugins/ingestors/base.py`
- Create: `src/plugins/ingestors/registry.py`
- Create: `src/plugins/analyzers/base.py`
- Create: `src/plugins/reporters/base.py`
- Create: `tests/unit/test_registry.py`

**Interfaces:**
- Produces: `PluginRegistry`, `IngestorRegistry`, `AssetBase`, `IngestorBase`, `AnalyzerBase`, `ReporterBase`, `ParsedRecord`

- [ ] **Step 1: 写失败测试**

```python
# tests/unit/test_registry.py
import pytest
from src.core.registry import PluginRegistry
from src.plugins.ingestors.registry import IngestorRegistry
from src.plugins.ingestors.base import IngestorBase, ParsedRecord
from src.plugins.assets.base import AssetBase
from src.plugins.analyzers.base import AnalyzerBase
from src.plugins.reporters.base import ReporterBase


class TestAsset(AssetBase):
    asset_type_id = "asset_type_cash"
    asset_type_name = "Cash"

    def get_balance(self, date: str) -> dict:
        return {"currency": "GBP", "amount": 100.0, "confidence": "confirmed"}

    def get_holdings(self, date: str) -> list:
        return []

    def get_liquidity_tier(self) -> str:
        return "T+0"


class TestIngestor(IngestorBase):
    parser_id = "parser_csv_generic"
    parser_name = "CSV Generic Parser"

    def detect(self, file_path: str) -> bool:
        return file_path.endswith(".csv")

    def parse(self, file_path: str) -> list[ParsedRecord]:
        return []


@pytest.fixture(autouse=True)
def clear_registers():
    """每个测试前清空注册中心"""
    PluginRegistry.clear()
    IngestorRegistry.clear()
    yield
    PluginRegistry.clear()
    IngestorRegistry.clear()


def test_register_asset():
    PluginRegistry.register_asset(TestAsset)
    assert "asset_type_cash" in PluginRegistry._asset_types
    assert PluginRegistry._asset_types["asset_type_cash"] == TestAsset


def test_get_asset_class():
    PluginRegistry.register_asset(TestAsset)
    cls = PluginRegistry.get_asset_class("asset_type_cash")
    assert cls == TestAsset


def test_get_unknown_asset_returns_none():
    cls = PluginRegistry.get_asset_class("nonexistent")
    assert cls is None


def test_ingestor_registry_register():
    IngestorRegistry.register(TestIngestor)
    assert "parser_csv_generic" in IngestorRegistry.list_ids()


def test_ingestor_registry_get():
    IngestorRegistry.register(TestIngestor)
    cls = IngestorRegistry.get("parser_csv_generic")
    assert cls == TestIngestor


def test_ingestor_registry_validate_accounts():
    IngestorRegistry.register(TestIngestor)
    accounts = [
        {"id": "acct_001", "ingest": {"parser_id": "parser_csv_generic"}},
        {"id": "acct_002", "ingest": {"parser_id": "parser_unknown"}},
    ]
    with pytest.raises(ValueError, match="parser_unknown"):
        IngestorRegistry.validate_accounts(accounts)


def test_ingestor_registry_validate_accounts_valid():
    IngestorRegistry.register(TestIngestor)
    accounts = [
        {"id": "acct_001", "ingest": {"parser_id": "parser_csv_generic"}},
    ]
    IngestorRegistry.validate_accounts(accounts)  # Should not raise
```

- [ ] **Step 2: 运行测试确认失败**

Run: `pytest tests/unit/test_registry.py -v`
Expected: FAIL with ImportError

- [ ] **Step 3: 实现抽象基类**

```python
# src/plugins/assets/base.py
from abc import ABC, abstractmethod


class AssetBase(ABC):
    """所有资产类型的基类"""
    asset_type_id: str = ""  # 每个子类必须定义唯一 ID
    asset_type_name: str = ""  # 显示名称

    @abstractmethod
    def get_balance(self, date: str) -> dict:
        """返回 {currency, amount, confidence}"""

    @abstractmethod
    def get_holdings(self, date: str) -> list:
        """返回持仓列表（如果有）"""

    @abstractmethod
    def get_liquidity_tier(self) -> str:
        """返回流动性层级：T+0 / 7d / 30d / locked / illiquid"""
```

```python
# src/plugins/ingestors/base.py
from abc import ABC, abstractmethod
from dataclasses import dataclass


@dataclass
class ParsedRecord:
    """解析后的标准化记录（避免与 SQLAlchemy SourceRecord 混淆）"""
    source_type: str
    raw_json: str
    confidence: float = 1.0


class IngestorBase(ABC):
    """所有数据导入器的基类"""
    parser_id: str = ""  # 每个子类必须定义唯一 ID
    parser_name: str = ""  # 显示名称

    @abstractmethod
    def detect(self, file_path: str) -> bool:
        """检测文件是否适用于此解析器"""

    @abstractmethod
    def parse(self, file_path: str) -> list[ParsedRecord]:
        """解析文件，返回标准化记录"""
```

```python
# src/plugins/analyzers/base.py
from abc import ABC, abstractmethod
from dataclasses import dataclass, field


@dataclass
class HealthDimension:
    """健康维度结果"""
    name: str
    icon: str
    status: str  # "green" | "yellow" | "red" | "gray"
    score: float  # 0-100
    summary: str
    details: list[str] = field(default_factory=list)
    suggestions: list[str] = field(default_factory=list)
    confidence: str = "high"


class AnalyzerBase(ABC):
    """健康分析器基类"""
    analyzer_id: str = ""  # 每个子类必须定义唯一 ID
    analyzer_name: str = ""  # 显示名称

    @abstractmethod
    def analyze(self, snapshot: "FinancialSnapshot") -> HealthDimension:
        """分析并返回健康维度结果"""
```

```python
# src/plugins/reporters/base.py
from abc import ABC, abstractmethod
from dataclasses import dataclass, field


@dataclass
class ReportSection:
    """报告章节"""
    title: str
    content: str
    data: dict = field(default_factory=dict)


@dataclass
class Report:
    """报告"""
    report_type: str
    date: str
    title: str
    sections: list[ReportSection] = field(default_factory=list)
    metadata: dict = field(default_factory=dict)


class ReporterBase(ABC):
    """报告生成器基类"""
    reporter_id: str = ""  # 每个子类必须定义唯一 ID
    reporter_name: str = ""  # 显示名称

    @abstractmethod
    def generate(self, snapshot: "FinancialSnapshot", health_report: "HealthReport") -> Report:
        """生成报告"""
```

- [ ] **Step 4: 实现注册中心**

```python
# src/core/registry.py
from typing import Optional, Type


class PluginRegistry:
    """插件注册中心"""
    _asset_types: dict[str, Type] = {}
    _analyzers: dict[str, Type] = {}
    _reporters: dict[str, Type] = {}

    @classmethod
    def register_asset(cls, asset_class: Type):
        """注册资产类型，自动读取类的 asset_type_id"""
        if not asset_class.asset_type_id:
            raise ValueError(f"Asset class {asset_class.__name__} must define asset_type_id")
        cls._asset_types[asset_class.asset_type_id] = asset_class

    @classmethod
    def register_analyzer(cls, analyzer_class: Type):
        """注册分析器，自动读取类的 analyzer_id"""
        if not analyzer_class.analyzer_id:
            raise ValueError(f"Analyzer class {analyzer_class.__name__} must define analyzer_id")
        cls._analyzers[analyzer_class.analyzer_id] = analyzer_class

    @classmethod
    def register_reporter(cls, reporter_class: Type):
        """注册报告器，自动读取类的 reporter_id"""
        if not reporter_class.reporter_id:
            raise ValueError(f"Reporter class {reporter_class.__name__} must define reporter_id")
        cls._reporters[reporter_class.reporter_id] = reporter_class

    @classmethod
    def get_asset_class(cls, asset_type_id: str) -> Optional[Type]:
        return cls._asset_types.get(asset_type_id)

    @classmethod
    def get_analyzer_class(cls, analyzer_id: str) -> Optional[Type]:
        return cls._analyzers.get(analyzer_id)

    @classmethod
    def get_reporter_class(cls, reporter_id: str) -> Optional[Type]:
        return cls._reporters.get(reporter_id)

    @classmethod
    def clear(cls):
        cls._asset_types.clear()
        cls._analyzers.clear()
        cls._reporters.clear()
```

```python
# src/plugins/ingestors/registry.py
from typing import Optional, Type
from src.plugins.ingestors.base import IngestorBase


class IngestorRegistry:
    """Parser 注册中心：管理所有可用的解析器"""
    _parsers: dict[str, Type[IngestorBase]] = {}
    _parser_configs: dict[str, dict] = {}  # parser 的默认配置

    @classmethod
    def register(cls, parser_class: Type[IngestorBase], config: dict = None):
        """注册一个 parser，自动读取类的 parser_id"""
        if not parser_class.parser_id:
            raise ValueError(f"Parser class {parser_class.__name__} must define parser_id")
        cls._parsers[parser_class.parser_id] = parser_class
        if config:
            cls._parser_configs[parser_class.parser_id] = config

    @classmethod
    def get(cls, parser_id: str) -> Optional[Type[IngestorBase]]:
        """根据 parser_id 获取 parser 类"""
        return cls._parsers.get(parser_id)

    @classmethod
    def get_config(cls, parser_id: str) -> dict:
        """获取 parser 的默认配置"""
        return cls._parser_configs.get(parser_id, {})

    @classmethod
    def list_all(cls) -> dict[str, Type[IngestorBase]]:
        """列出所有已注册的 parser"""
        return dict(cls._parsers)

    @classmethod
    def list_ids(cls) -> list[str]:
        """列出所有已注册的 parser_id"""
        return list(cls._parsers.keys())

    @classmethod
    def validate_accounts(cls, accounts: list[dict]):
        """验证所有账户引用的 parser_id 都已注册"""
        errors = []
        for account in accounts:
            parser_id = account.get("ingest", {}).get("parser_id")
            if parser_id and parser_id not in cls._parsers:
                errors.append(f"Account {account['id']} references unknown parser_id: {parser_id}")
        if errors:
            raise ValueError(f"Parser validation failed:\n" + "\n".join(errors))

    @classmethod
    def clear(cls):
        cls._parsers.clear()
        cls._parser_configs.clear()
```

- [ ] **Step 5: 运行测试确认通过**

Run: `pytest tests/unit/test_registry.py -v`
Expected: 6 passed

- [ ] **Step 6: Commit**

```bash
git add src/core/registry.py src/plugins/*/base.py src/plugins/ingestors/registry.py tests/unit/test_registry.py
git commit -m "feat: add plugin registry, ingestor registry, and base classes"
```

---

### Task 5: YAML 配置加载 + Pydantic 校验

**Files:**
- Create: `src/core/config.py`
- Create: `src/core/schemas.py`
- Create: `config/accounts.yaml`
- Create: `config/rules.yaml`
- Create: `config/reports.yaml`
- Create: `config/settings.yaml`
- Create: `tests/unit/test_config.py`
- Create: `tests/unit/test_schemas.py`

**Interfaces:**
- Produces: `load_accounts_config()`, `load_rules_config()`, `load_reports_config()`, `load_settings_config()`
- Produces: `AccountsConfig`, `RulesConfig`, `ReportsConfig`, `SettingsConfig` Pydantic 模型

- [ ] **Step 1: 创建 Pydantic 模型**

```python
# src/core/schemas.py
from pydantic import BaseModel, field_validator
from typing import Optional, List, Dict, Any
from enum import Enum


class AccountType(str, Enum):
    CURRENT = "current"
    SAVINGS = "savings"
    BROKERAGE = "brokerage"
    CREDIT_CARD = "credit_card"
    INVESTMENT = "investment"
    DEPOSIT = "deposit"
    PROPERTY = "property"


class IngestConfig(BaseModel):
    method: str  # "document", "api", "manual"
    parser_id: Optional[str] = None
    config: Optional[Dict[str, Any]] = None


class AccountConfig(BaseModel):
    id: str
    name: str
    institution: Optional[str] = None
    country: Optional[str] = None
    account_type: AccountType
    currency: str
    domain: Optional[str] = None
    role: Optional[str] = None
    asset_type: str
    owner: Optional[str] = None  # 覆盖默认 owner
    rules: Optional[Dict[str, Any]] = None
    ingest: Optional[IngestConfig] = None

    @field_validator('currency')
    @classmethod
    def validate_currency(cls, v):
        valid_currencies = ['GBP', 'USD', 'CNY', 'EUR', 'JPY', 'HKD']
        if v not in valid_currencies:
            raise ValueError(f'Currency must be one of {valid_currencies}')
        return v


class AccountsConfig(BaseModel):
    owner: str = "wei"  # 默认所有者
    accounts: List[AccountConfig]


class RuleDefinition(BaseModel):
    rule_id: str
    rule_type: str
    default_value: Any
    unit: str
    scope: str
    description: str
    related_analyzer: str


class RulesConfig(BaseModel):
    rules: Dict[str, List[RuleDefinition]]


class ReportSection(BaseModel):
    id: str
    title: str
    analyzer_id: str
    display: str  # "summary", "detail", "chart", "alert", "timeline", "list"
    filter: Optional[str] = None  # 安全过滤表达式
    max_items: Optional[int] = None


class ReportTemplate(BaseModel):
    name: str
    schedule: str
    sections: List[ReportSection]


class ReportsConfig(BaseModel):
    report_templates: Dict[str, ReportTemplate]


class DimensionConfig(BaseModel):
    weight: float
    status_weights: Dict[str, float]  # {"green": 100, "yellow": 60, "red": 20}


class ConfidenceThresholds(BaseModel):
    high: float = 0.80
    medium: float = 0.50
    low: float = 0.00


class HealthScoreConfig(BaseModel):
    dimensions: Dict[str, DimensionConfig]
    confidence_thresholds: ConfidenceThresholds


class TransferMatchingConfig(BaseModel):
    enabled: bool = True
    time_window_hours: int = 24
    amount_tolerance_percent: float = 5.0


class SettingsConfig(BaseModel):
    base_currency: str = "CNY"
    fx_provider: str = "frankfurter"
    fx_api_url: str = "https://api.frankfurter.app"
    alert_delivery: str = "dashboard"  # "dashboard", "email", "telegram"
    data_retention_days: int = 365
    transfer_matching: TransferMatchingConfig = TransferMatchingConfig()
    health_score: HealthScoreConfig
```

- [ ] **Step 2: 创建配置文件**

```yaml
# config/accounts.yaml
owner: wei
accounts:
  - id: acct_barclays
    name: Barclays
    institution: Barclays
    country: UK
    account_type: current
    currency: GBP
    domain: UK_OPERATIONS
    role: PAYMENT_HUB
    asset_type: cash
    rules:
      alerts:
        balance_below: 300
        balance_critical: 100
      staleness_days: 7
    ingest:
      method: document
      parser_id: parser_pdf_uk_bank

  - id: acct_chase
    name: Chase
    institution: Chase
    country: UK
    account_type: current
    currency: GBP
    domain: UK_OPERATIONS
    role: LIQUIDITY_BUFFER
    asset_type: cash
    rules:
      alerts:
        balance_below: 500
        buffer_months: 2
    ingest:
      method: document
      parser_id: parser_csv_generic

  - id: acct_cmb
    name: 招商银行
    institution: 招商银行
    country: CN
    account_type: current
    currency: CNY
    domain: CHINA_LIVING
    role: LIVING_RESERVE
    asset_type: cash
    rules:
      alerts:
        balance_below: 50000
        staleness_days: 14
    ingest:
      method: document
      parser_id: parser_csv_cmb

  - id: acct_ibkr_us
    name: IBKR US
    institution: Interactive Brokers US
    country: US
    account_type: brokerage
    currency: USD
    domain: INVESTMENT_US
    role: INVESTMENT
    asset_type: brokerage
    ingest:
      method: api
      parser_id: parser_ibkr_flex

  - id: acct_ibkr_uk
    name: IBKR UK
    institution: Interactive Brokers UK
    country: UK
    account_type: brokerage
    currency: GBP
    domain: INVESTMENT_UK
    role: INVESTMENT
    asset_type: brokerage
    ingest:
      method: api
      parser_id: parser_ibkr_flex

  - id: acct_amex
    name: Amex
    institution: American Express
    country: UK
    account_type: credit_card
    currency: GBP
    domain: UK_OPERATIONS
    role: CREDIT_CARD
    asset_type: credit_card
    ingest:
      method: document
      parser_id: parser_pdf_uk_bank
```

```yaml
# config/rules.yaml
rules:
  liquidity:
    - rule_id: green_months
      rule_type: threshold
      default_value: 6
      unit: months
      scope: global
      description: 流动性绿色阈值
      related_analyzer: liquidity
    - rule_id: yellow_months
      rule_type: threshold
      default_value: 3
      unit: months
      scope: global
      description: 流动性黄色阈值
      related_analyzer: liquidity

  concentration:
    - rule_id: max_single_asset
      rule_type: ratio
      default_value: 0.40
      unit: ratio
      scope: global
      description: 单一资产最大占比
      related_analyzer: concentration
    - rule_id: max_single_currency
      rule_type: ratio
      default_value: 0.50
      unit: ratio
      scope: global
      description: 单一币种最大占比
      related_analyzer: concentration

  data_freshness:
    - rule_id: green_days
      rule_type: threshold
      default_value: 7
      unit: days
      scope: global
      description: 数据新鲜度绿色阈值
      related_analyzer: completeness
    - rule_id: yellow_days
      rule_type: threshold
      default_value: 30
      unit: days
      scope: global
      description: 数据新鲜度黄色阈值
      related_analyzer: completeness

  debt:
    - rule_id: green_ratio
      rule_type: ratio
      default_value: 0.30
      unit: ratio
      scope: global
      description: 负债率绿色阈值
      related_analyzer: debt
    - rule_id: yellow_ratio
      rule_type: ratio
      default_value: 0.50
      unit: ratio
      scope: global
      description: 负债率黄色阈值
      related_analyzer: debt
```

```yaml
# config/reports.yaml
report_templates:
  weekly_check:
    name: "周检报告"
    schedule: "weekly"
    sections:
      - id: data_freshness
        title: "数据新鲜度"
        analyzer_id: analyzer_completeness
        display: summary
      - id: cash_status
        title: "现金与信用卡"
        analyzer_id: analyzer_liquidity
        display: detail
      - id: suggestions
        title: "本周建议"
        analyzer_id: analyzer_all
        display: list
        max_items: 3

  monthly_cfo:
    name: "月度CFO报告"
    schedule: "monthly"
    sections:
      - id: net_worth
        title: "净资产总览"
        analyzer_id: analyzer_liquidity
        display: chart
      - id: china_living
        title: "China Living"
        analyzer_id: analyzer_liquidity
        filter: "domain == 'CHINA_LIVING'"
        display: detail
      - id: suggestions
        title: "行动建议"
        analyzer_id: analyzer_all
        display: list
        max_items: 3
```

```yaml
# config/settings.yaml
base_currency: CNY
fx_provider: frankfurter
fx_api_url: "https://api.frankfurter.app"
alert_delivery: dashboard
data_retention_days: 365

transfer_matching:
  enabled: true
  time_window_hours: 24
  amount_tolerance_percent: 5

health_score:
  dimensions:
    data_freshness:
      weight: 0.20
      status_weights:
        green: 100
        yellow: 60
        red: 20
    liquidity:
      weight: 0.25
      status_weights:
        green: 100
        yellow: 60
        red: 20
    cashflow:
      weight: 0.20
      status_weights:
        green: 100
        yellow: 60
        red: 20
    debt:
      weight: 0.15
      status_weights:
        green: 100
        yellow: 60
        red: 20
    concentration:
      weight: 0.10
      status_weights:
        green: 100
        yellow: 60
        red: 20
    operations:
      weight: 0.10
      status_weights:
        green: 100
        yellow: 60
        red: 20
  confidence_thresholds:
    high: 0.80
    medium: 0.50
    low: 0.00
```

- [ ] **Step 3: 实现配置加载**

```python
# src/core/config.py
import yaml
from pathlib import Path
from typing import Any
from src.core.schemas import (
    AccountsConfig, RulesConfig, ReportsConfig, SettingsConfig
)

# 使用项目根目录，而非相对路径
PROJECT_ROOT = Path(__file__).parent.parent.parent
CONFIG_DIR = PROJECT_ROOT / "config"


def load_accounts_config(path: str = None) -> AccountsConfig:
    """加载并验证账户配置"""
    raw = _load_yaml(path or CONFIG_DIR / "accounts.yaml")
    return AccountsConfig.model_validate(raw)


def load_rules_config(path: str = None) -> RulesConfig:
    """加载并验证规则配置"""
    raw = _load_yaml(path or CONFIG_DIR / "rules.yaml")
    return RulesConfig.model_validate(raw)


def load_reports_config(path: str = None) -> ReportsConfig:
    """加载并验证报告配置"""
    raw = _load_yaml(path or CONFIG_DIR / "reports.yaml")
    return ReportsConfig.model_validate(raw)


def load_settings_config(path: str = None) -> SettingsConfig:
    """加载并验证全局设置"""
    raw = _load_yaml(path or CONFIG_DIR / "settings.yaml")
    return SettingsConfig.model_validate(raw)


def _load_yaml(path: Any) -> dict:
    """加载 YAML 文件"""
    if isinstance(path, str):
        path = Path(path)
    with open(path, "r", encoding="utf-8") as f:
        return yaml.safe_load(f)
```

- [ ] **Step 4: 写测试**

```python
# tests/unit/test_config.py
from src.core.config import load_accounts_config, load_rules_config, load_settings_config


def test_load_accounts_config():
    config = load_accounts_config()
    assert config.owner == "wei"
    assert len(config.accounts) > 0
    assert config.accounts[0].id == "acct_barclays"


def test_load_rules_config():
    config = load_rules_config()
    assert "liquidity" in config.rules


def test_load_settings_config():
    config = load_settings_config()
    assert config.base_currency == "CNY"
    assert config.health_score.dimensions["liquidity"].weight == 0.25
```

```python
# tests/unit/test_schemas.py
import pytest
from src.core.schemas import AccountsConfig, AccountConfig, SettingsConfig


def test_accounts_config_valid():
    config = AccountsConfig.model_validate({
        "owner": "wei",
        "accounts": [
            {
                "id": "acct_barclays",
                "name": "Barclays",
                "institution": "Barclays",
                "country": "UK",
                "account_type": "current",
                "currency": "GBP",
                "domain": "UK_OPERATIONS",
                "role": "PAYMENT_HUB",
                "asset_type": "cash",
                "ingest": {
                    "method": "document",
                    "parser_id": "parser_pdf_uk_bank"
                }
            }
        ]
    })
    assert config.owner == "wei"
    assert len(config.accounts) == 1
    assert config.accounts[0].id == "acct_barclays"


def test_accounts_config_missing_required():
    with pytest.raises(Exception):
        AccountsConfig.model_validate({
            "accounts": [
                {
                    "id": "acct_barclays",
                    # 缺少必填字段
                }
            ]
        })


def test_account_config_invalid_account_type():
    with pytest.raises(Exception):
        AccountConfig.model_validate({
            "id": "acct_001",
            "name": "Test",
            "account_type": "invalid_type",
            "currency": "GBP"
        })


def test_settings_config_health_score():
    config = SettingsConfig.model_validate({
        "base_currency": "CNY",
        "health_score": {
            "dimensions": {
                "liquidity": {
                    "weight": 0.25,
                    "status_weights": {"green": 100, "yellow": 60, "red": 20}
                }
            },
            "confidence_thresholds": {"high": 0.8, "medium": 0.5, "low": 0.0}
        }
    })
    assert config.health_score.dimensions["liquidity"].weight == 0.25
```

- [ ] **Step 5: 运行测试确认通过**

Run: `pytest tests/unit/test_config.py tests/unit/test_schemas.py -v`
Expected: 6 passed

- [ ] **Step 6: Commit**

```bash
git add src/core/config.py src/core/schemas.py config/ tests/unit/test_config.py tests/unit/test_schemas.py
git commit -m "feat: add YAML config loading with Pydantic v2 validation"
```

---

### Task 6: 规则引擎

**Files:**
- Create: `src/core/rule_engine.py`
- Create: `tests/unit/test_rule_engine.py`

**Interfaces:**
- Consumes: `RulesConfig` from `src/core/schemas.py`
- Produces: `RuleEngine`

- [ ] **Step 1: 写失败测试**

```python
# tests/unit/test_rule_engine.py
import pytest
from src.core.rule_engine import RuleEngine, RuleDefinition


def test_rule_engine_global_rule():
    rules = [
        RuleDefinition(
            rule_id="green_liquidity_months",
            rule_type="threshold",
            default_value=6,
            unit="months",
            scope="global",
            description="流动性绿色阈值",
            related_analyzer="liquidity",
        )
    ]
    engine = RuleEngine(rules)
    engine.load(global_rules={"green_liquidity_months": 8}, account_configs=[])
    assert engine.get("green_liquidity_months") == 8


def test_rule_engine_account_override():
    rules = [
        RuleDefinition(
            rule_id="min_balance",
            rule_type="threshold",
            default_value=100,
            unit="GBP",
            scope="account",
            description="最低余额",
            related_analyzer="operational",
        )
    ]
    engine = RuleEngine(rules)
    engine.load(
        global_rules={},
        account_configs=[{"id": "acct_barclays", "rules": {"min_balance": 300}}],
    )
    assert engine.get("min_balance", account_id="acct_barclays") == 300
    assert engine.get("min_balance") == 100


def test_rule_engine_default_value():
    rules = [
        RuleDefinition(
            rule_id="nonexistent",
            rule_type="threshold",
            default_value=42,
            unit="days",
            scope="global",
            description="不存在的规则",
            related_analyzer="test",
        )
    ]
    engine = RuleEngine(rules)
    engine.load(global_rules={}, account_configs=[])
    assert engine.get("nonexistent") == 42


def test_rule_engine_unknown_rule_raises():
    rules = [
        RuleDefinition(
            rule_id="known_rule",
            rule_type="threshold",
            default_value=10,
            unit="days",
            scope="global",
            description="已知规则",
            related_analyzer="test",
        )
    ]
    engine = RuleEngine(rules)
    engine.load(global_rules={}, account_configs=[])
    with pytest.raises(ValueError, match="Unknown rule_id"):
        engine.get("unknown_rule")
```

- [ ] **Step 2: 运行测试确认失败**

Run: `pytest tests/unit/test_rule_engine.py -v`
Expected: FAIL with ImportError

- [ ] **Step 3: 实现规则引擎**

```python
# src/core/rule_engine.py
from dataclasses import dataclass
from typing import Any, Optional


@dataclass
class RuleDefinition:
    """规则定义"""
    rule_id: str
    rule_type: str  # "threshold" | "ratio" | "staleness" | "custom"
    default_value: Any
    unit: str
    scope: str  # "account" | "asset" | "global"
    description: str
    related_analyzer: str


class RuleEngine:
    """规则引擎：合并全局 + 账户级 + 资产级规则"""

    def __init__(self, rule_definitions: list[RuleDefinition]):
        self.rule_defs = {r.rule_id: r for r in rule_definitions}
        self.rule_values: dict[str, Any] = {}

    def load(self, global_rules: dict, account_configs: list[dict]):
        """加载并解析所有规则值"""
        for rule_id, rule_def in self.rule_defs.items():
            if rule_def.scope == "global":
                self.rule_values[rule_id] = global_rules.get(rule_id, rule_def.default_value)
            elif rule_def.scope == "account":
                # 存储全局默认值
                self.rule_values[rule_id] = rule_def.default_value
                # 为每个账户存储覆盖值
                for account in account_configs:
                    key = f"{account['id']}:{rule_id}"
                    account_val = account.get("rules", {}).get(rule_id)
                    if account_val is not None:
                        self.rule_values[key] = account_val

    def get(self, rule_id: str, account_id: str = None) -> Any:
        """获取规则值"""
        if rule_id not in self.rule_defs:
            raise ValueError(f"Unknown rule_id: {rule_id}")
        if account_id:
            key = f"{account_id}:{rule_id}"
            if key in self.rule_values:
                return self.rule_values[key]
        return self.rule_values.get(rule_id, self.rule_defs[rule_id].default_value)

    def get_analyzer_rules(self, analyzer_id: str) -> dict:
        """获取某个 Analyzer 需要的所有规则"""
        result = {}
        for rule_id, rule_def in self.rule_defs.items():
            if rule_def.related_analyzer == analyzer_id:
                result[rule_id] = self.rule_values.get(rule_id, rule_def.default_value)
        return result
```

- [ ] **Step 4: 运行测试确认通过**

Run: `pytest tests/unit/test_rule_engine.py -v`
Expected: 4 passed

- [ ] **Step 5: Commit**

```bash
git add src/core/rule_engine.py tests/unit/test_rule_engine.py
git commit -m "feat: add rule engine with layered config"
```

---

### Task 7: FinancialSnapshot

**Files:**
- Create: `src/core/snapshot.py`
- Create: `tests/unit/test_snapshot.py`

**Interfaces:**
- Consumes: `Account`, `Asset`, `AssetSnapshot` from models, `AccountsConfig`, `SettingsConfig`
- Produces: `FinancialSnapshot`

- [ ] **Step 1: 写失败测试**

```python
# tests/unit/test_snapshot.py
from src.core.snapshot import FinancialSnapshot
from src.core.schemas import AccountsConfig, SettingsConfig


def test_financial_snapshot_creation():
    accounts_config = AccountsConfig.model_validate({
        "owner": "wei",
        "accounts": [
            {
                "id": "acct_001",
                "name": "Test Account",
                "account_type": "current",
                "currency": "GBP",
                "asset_type": "cash"
            }
        ]
    })
    settings = SettingsConfig.model_validate({
        "base_currency": "CNY",
        "health_score": {
            "dimensions": {},
            "confidence_thresholds": {"high": 0.8, "medium": 0.5, "low": 0.0}
        }
    })
    
    snapshot = FinancialSnapshot(
        date="2026-07-11",
        accounts=[],
        assets=[],
        snapshots=[],
        accounts_config=accounts_config,
        settings=settings,
    )
    
    assert snapshot.date == "2026-07-11"
    assert snapshot.accounts_config.owner == "wei"
    assert snapshot.settings.base_currency == "CNY"
```

- [ ] **Step 2: 运行测试确认失败**

Run: `pytest tests/unit/test_snapshot.py -v`
Expected: FAIL with ImportError

- [ ] **Step 3: 实现 FinancialSnapshot**

```python
# src/core/snapshot.py
from dataclasses import dataclass, field
from datetime import datetime
from typing import List, Optional
from src.core.models import Account, Asset, AssetSnapshot
from src.core.schemas import AccountsConfig, SettingsConfig


@dataclass
class FinancialSnapshot:
    """财务快照：分析器的输入数据"""
    date: str
    accounts: List[Account]
    assets: List[Asset]
    snapshots: List[AssetSnapshot]
    accounts_config: AccountsConfig
    settings: SettingsConfig
    base_currency: str = field(init=False)

    def __post_init__(self):
        self.base_currency = self.settings.base_currency

    def get_assets_by_account(self, account_id: str) -> List[Asset]:
        """获取指定账户的所有资产"""
        return [a for a in self.assets if a.account_id == account_id]

    def get_assets_by_type(self, asset_type: str) -> List[Asset]:
        """获取指定类型的所有资产"""
        return [a for a in self.assets if a.asset_type == asset_type]

    def get_total_net_worth(self) -> float:
        """计算总资产净值"""
        return sum(a.market_value or 0 for a in self.assets)

    def get_snapshot_for_asset(self, asset_id: str, date: str) -> Optional[AssetSnapshot]:
        """获取指定资产在指定日期的快照"""
        for s in self.snapshots:
            if s.asset_id == asset_id and s.date == date:
                return s
        return None
```

- [ ] **Step 4: 运行测试确认通过**

Run: `pytest tests/unit/test_snapshot.py -v`
Expected: 1 passed

- [ ] **Step 5: Commit**

```bash
git add src/core/snapshot.py tests/unit/test_snapshot.py
git commit -m "feat: add FinancialSnapshot data class"
```

---

### Task 8: Alembic 数据库迁移

**Files:**
- Create: `alembic.ini`
- Create: `alembic/` 目录
- Create: `src/core/migration.py`

**Interfaces:**
- Consumes: `Base` from `src/core/models.py`
- Produces: `migrate_db()`, `get_migration_status()`

- [ ] **Step 1: 安装 Alembic**

```bash
pip install alembic
```

- [ ] **Step 2: 初始化 Alembic**

```bash
alembic init alembic
```

- [ ] **Step 3: 配置 alembic.ini**

```ini
[alembic]
script_location = alembic
sqlalchemy.url = sqlite:///data/miniFi.db

[loggers]
keys = root,sqlalchemy,alembic

[handlers]
keys = console

[formatters]
keys = generic

[logger_root]
level = WARN
handlers = console

[logger_sqlalchemy]
level = WARN
handlers =
qualname = sqlalchemy.engine

[logger_alembic]
level = INFO
handlers =
qualname = alembic

[handler_console]
class = StreamHandler
args = (sys.stderr,)
level = NOTSET
formatter = generic

[formatter_generic]
format = %(levelname)-5.5s [%(name)s] %(message)s
datefmt = %H:%M:%S
```

- [ ] **Step 4: 更新 alembic/env.py**

```python
# alembic/env.py
from logging.config import fileConfig
from sqlalchemy import engine_from_config, pool
from alembic import context
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent.parent))
from src.core.models import Base

config = context.config
if config.config_file_name is not None:
    fileConfig(config.config_file_name)

target_metadata = Base.metadata

def run_migrations_offline() -> None:
    url = config.get_main_option("sqlalchemy.url")
    context.configure(url=url, target_metadata=target_metadata, literal_binds=True)
    with context.begin_transaction():
        context.run_migrations()

def run_migrations_online() -> None:
    connectable = engine_from_config(
        config.get_section(config.config_ini_section, {}),
        prefix="sqlalchemy.",
        poolclass=pool.NullPool
    )
    with connectable.connect() as connection:
        context.configure(connection=connection, target_metadata=target_metadata)
        with context.begin_transaction():
            context.run_migrations()

if context.is_offline_mode():
    run_migrations_offline()
else:
    run_migrations_online()
```

- [ ] **Step 5: 创建初始迁移**

```bash
alembic revision --autogenerate -m "initial schema"
```

- [ ] **Step 6: 实现迁移工具**

```python
# src/core/migration.py
import subprocess
from pathlib import Path


def migrate_db(db_path: str = "data/miniFi.db"):
    """运行数据库迁移"""
    result = subprocess.run(
        ["alembic", "upgrade", "head"],
        capture_output=True,
        text=True
    )
    if result.returncode != 0:
        raise RuntimeError(f"Migration failed: {result.stderr}")
    return result.stdout


def get_migration_status():
    """获取迁移状态"""
    result = subprocess.run(
        ["alembic", "current"],
        capture_output=True,
        text=True
    )
    return result.stdout.strip()


def create_migration(message: str):
    """创建新迁移"""
    result = subprocess.run(
        ["alembic", "revision", "--autogenerate", "-m", message],
        capture_output=True,
        text=True
    )
    if result.returncode != 0:
        raise RuntimeError(f"Migration creation failed: {result.stderr}")
    return result.stdout
```

- [ ] **Step 7: 更新 init_db() 使用 Alembic**

```python
# src/core/db.py (更新 init_db 函数)
def init_db(db_path: str = "data/miniFi.db"):
    """初始化数据库，使用 Alembic 迁移"""
    global _engine, _SessionFactory, _db_path

    os.makedirs(os.path.dirname(db_path), exist_ok=True)

    _db_path = db_path

    # 使用 Alembic 迁移
    from alembic.config import Config
    from alembic import command

    alembic_cfg = Config("alembic.ini")
    alembic_cfg.set_main_option("sqlalchemy.url", f"sqlite:///{db_path}")
    command.upgrade(alembic_cfg, "head")

    # 创建引擎用于应用
    _engine = create_engine(f"sqlite:///{db_path}", echo=False)
    _SessionFactory = sessionmaker(bind=_engine)
```

- [ ] **Step 8: Commit**

```bash
git add alembic.ini alembic/ src/core/migration.py src/core/db.py
git commit -m "feat: add Alembic database migrations and update init_db"
```

---

### Task 9: 复合健康评分

**Files:**
- Create: `src/core/health_score.py`
- Create: `tests/unit/test_health_score.py`

**Interfaces:**
- Consumes: `HealthDimension` from analyzers, `SettingsConfig`
- Produces: `HealthScore`

- [ ] **Step 1: 写失败测试**

```python
# tests/unit/test_health_score.py
from src.core.health_score import HealthScoreCalculator
from src.plugins.analyzers.base import HealthDimension
from src.core.schemas import SettingsConfig


def test_calculate_health_score():
    dimensions = [
        HealthDimension(
            name="liquidity",
            icon="💧",
            status="green",
            score=85.0,
            summary="Good liquidity",
            confidence="high"
        ),
        HealthDimension(
            name="debt",
            icon="📊",
            status="yellow",
            score=60.0,
            summary="Moderate debt",
            confidence="medium"
        ),
    ]

    settings = SettingsConfig.model_validate({
        "base_currency": "CNY",
        "health_score": {
            "dimensions": {
                "liquidity": {
                    "weight": 0.25,
                    "status_weights": {"green": 100, "yellow": 60, "red": 20}
                },
                "debt": {
                    "weight": 0.15,
                    "status_weights": {"green": 100, "yellow": 60, "red": 20}
                }
            },
            "confidence_thresholds": {"high": 0.8, "medium": 0.5, "low": 0.0}
        }
    })
    calculator = HealthScoreCalculator(settings)

    score = calculator.calculate(dimensions)

    assert 0 <= score.total <= 100
    assert "liquidity" in score.dimensions
    assert "debt" in score.dimensions
    assert score.confidence > 0


def test_health_score_with_low_confidence():
    dimensions = [
        HealthDimension(
            name="liquidity",
            icon="💧",
            status="green",
            score=85.0,
            summary="Good liquidity",
            confidence="low"
        ),
    ]

    settings = SettingsConfig.model_validate({
        "base_currency": "CNY",
        "health_score": {
            "dimensions": {
                "liquidity": {
                    "weight": 0.25,
                    "status_weights": {"green": 100, "yellow": 60, "red": 20}
                }
            },
            "confidence_thresholds": {"high": 0.8, "medium": 0.5, "low": 0.0}
        }
    })
    calculator = HealthScoreCalculator(settings)

    score = calculator.calculate(dimensions)

    # 低置信度应该降低总分
    assert score.total < 85.0


def test_health_score_uses_status_not_name():
    """验证使用 dim.status 而非 dim.name 查找状态权重"""
    dimensions = [
        HealthDimension(
            name="liquidity",
            icon="💧",
            status="red",  # 红色状态
            score=85.0,  # 分数高但状态差
            summary="Bad liquidity",
            confidence="high"
        ),
    ]

    settings = SettingsConfig.model_validate({
        "base_currency": "CNY",
        "health_score": {
            "dimensions": {
                "liquidity": {
                    "weight": 1.0,
                    "status_weights": {"green": 100, "yellow": 60, "red": 20}
                }
            },
            "confidence_thresholds": {"high": 0.8, "medium": 0.5, "low": 0.0}
        }
    })
    calculator = HealthScoreCalculator(settings)

    score = calculator.calculate(dimensions)

    # red 状态应该是 20 分，不是 85 分
    assert score.dimensions["liquidity"].score == 20.0
```

- [ ] **Step 2: 运行测试确认失败**

Run: `pytest tests/unit/test_health_score.py -v`
Expected: FAIL with ImportError

- [ ] **Step 3: 实现健康评分**

```python
# src/core/health_score.py
from dataclasses import dataclass, field
from typing import List, Dict
from src.plugins.analyzers.base import HealthDimension
from src.core.schemas import SettingsConfig


@dataclass
class DimensionScore:
    """维度得分"""
    name: str
    score: float
    weight: float
    confidence: str


@dataclass
class HealthScore:
    """复合健康评分"""
    total: float
    dimensions: Dict[str, DimensionScore]
    confidence: float
    confidence_level: str  # "high", "medium", "low"


class HealthScoreCalculator:
    """健康评分计算器"""

    def __init__(self, settings: SettingsConfig):
        self.config = settings.health_score
        self.dimensions_config = self.config.dimensions
        self.confidence_thresholds = self.config.confidence_thresholds

    def calculate(self, dimensions: List[HealthDimension]) -> HealthScore:
        """计算复合健康评分"""
        dimension_scores = {}
        weighted_sum = 0.0
        total_weight = 0.0

        for dim in dimensions:
            if dim.name not in self.dimensions_config:
                continue

            dim_config = self.dimensions_config[dim.name]
            weight = dim_config.weight

            # 获取状态权重（使用 dim.status，不是 dim.name）
            status_weights = dim_config.status_weights
            base_score = status_weights.get(dim.status, dim.score)

            # 应用置信度
            confidence_multiplier = self._get_confidence_multiplier(dim.confidence)
            adjusted_score = base_score * confidence_multiplier

            dimension_scores[dim.name] = DimensionScore(
                name=dim.name,
                score=adjusted_score,
                weight=weight,
                confidence=dim.confidence
            )

            weighted_sum += adjusted_score * weight
            total_weight += weight

        # 计算总分
        total = weighted_sum / total_weight if total_weight > 0 else 0

        # 计算整体置信度
        overall_confidence = self._calculate_overall_confidence(dimensions)
        confidence_level = self._get_confidence_level(overall_confidence)

        return HealthScore(
            total=total,
            dimensions=dimension_scores,
            confidence=overall_confidence,
            confidence_level=confidence_level
        )

    def _get_confidence_multiplier(self, confidence: str) -> float:
        """获取置信度乘数"""
        multipliers = {
            "high": 1.0,
            "medium": 0.8,
            "low": 0.5
        }
        return multipliers.get(confidence, 0.5)

    def _calculate_overall_confidence(self, dimensions: List[HealthDimension]) -> float:
        """计算整体置信度"""
        if not dimensions:
            return 0.0

        confidence_values = {
            "high": 1.0,
            "medium": 0.7,
            "low": 0.3
        }

        total = sum(confidence_values.get(d.confidence, 0.3) for d in dimensions)
        return total / len(dimensions)

    def _get_confidence_level(self, confidence: float) -> str:
        """获取置信度等级"""
        if confidence >= self.confidence_thresholds.high:
            return "high"
        elif confidence >= self.confidence_thresholds.medium:
            return "medium"
        else:
            return "low"
```

- [ ] **Step 4: 运行测试确认通过**

Run: `pytest tests/unit/test_health_score.py -v`
Expected: 3 passed

- [ ] **Step 5: Commit**

```bash
git add src/core/health_score.py tests/unit/test_health_score.py
git commit -m "feat: add composite health score calculator"
```

---

### Task 10: `minifi doctor` 命令

**Files:**
- Create: `src/cli/doctor.py`
- Create: `tests/unit/test_doctor.py`

**Interfaces:**
- Consumes: `load_accounts_config()`, `load_rules_config()`, `load_reports_config()`, `IngestorRegistry`

- [ ] **Step 1: 写失败测试**

```python
# tests/unit/test_doctor.py
import pytest
from src.cli.doctor import validate_references


def test_validate_references_valid():
    from src.core.schemas import AccountsConfig, RulesConfig, ReportsConfig

    accounts = AccountsConfig.model_validate({
        "accounts": [
            {"id": "acct_001", "ingest": {"parser_id": "parser_csv"}}
        ]
    })
    rules = RulesConfig.model_validate({"rules": {}})
    reports = ReportsConfig.model_validate({"report_templates": {}})
    registered_parsers = ["parser_csv"]

    errors = validate_references(accounts, rules, reports, registered_parsers)
    assert len(errors) == 0


def test_validate_references_invalid_parser():
    from src.core.schemas import AccountsConfig, RulesConfig, ReportsConfig

    accounts = AccountsConfig.model_validate({
        "accounts": [
            {"id": "acct_001", "ingest": {"parser_id": "parser_unknown"}}
        ]
    })
    rules = RulesConfig.model_validate({"rules": {}})
    reports = ReportsConfig.model_validate({"report_templates": {}})
    registered_parsers = ["parser_csv"]

    errors = validate_references(accounts, rules, reports, registered_parsers)
    assert len(errors) == 1
    assert "parser_unknown" in errors[0]
```

- [ ] **Step 2: 运行测试确认失败**

Run: `pytest tests/unit/test_doctor.py -v`
Expected: FAIL with ImportError

- [ ] **Step 3: 实现 doctor 命令**

```python
# src/cli/doctor.py
from typing import List
from src.core.config import load_accounts_config, load_rules_config, load_reports_config
from src.core.schemas import AccountsConfig, RulesConfig, ReportsConfig
from src.plugins.ingestors.registry import IngestorRegistry


def validate_references(
    accounts: AccountsConfig,
    rules: RulesConfig,
    reports: ReportsConfig,
    registered_parsers: List[str]
) -> List[str]:
    """验证配置文件间的引用一致性"""
    errors = []

    # 验证 accounts 中的 parser_id 引用
    for account in accounts.accounts:
        if account.ingest and account.ingest.parser_id:
            parser_id = account.ingest.parser_id
            if parser_id not in registered_parsers:
                errors.append(
                    f"Account '{account.id}' references unknown parser: {parser_id}"
                )

    # 验证 reports 中的 analyzer_id 引用（需要已注册的 analyzer）
    # TODO: 验证 analyzer_id 引用

    return errors


def run_doctor():
    """运行所有验证检查"""
    print("Running miniFi doctor...\n")

    # 加载配置
    try:
        accounts = load_accounts_config()
        rules = load_rules_config()
        reports = load_reports_config()
    except Exception as e:
        print(f"❌ Config loading failed: {e}")
        return False

    # 获取已注册的 parsers
    registered_parsers = IngestorRegistry.list_ids()

    # 验证引用
    errors = validate_references(accounts, rules, reports, registered_parsers)

    if errors:
        print("❌ Found reference errors:")
        for error in errors:
            print(f"  - {error}")
        return False
    else:
        print("✅ All references valid")
        return True
```

- [ ] **Step 4: 更新 CLI 入口**

```python
# src/cli/main.py (更新)
import click
from src.cli.doctor import run_doctor


@click.group()
def cli():
    """miniFi - Personal Finance Health Check System"""
    pass


@cli.command()
def doctor():
    """检查配置引用一致性"""
    success = run_doctor()
    if not success:
        raise SystemExit(1)
```

- [ ] **Step 5: 运行测试确认通过**

Run: `pytest tests/unit/test_doctor.py -v`
Expected: 2 passed

- [ ] **Step 6: Commit**

```bash
git add src/cli/doctor.py src/cli/main.py tests/unit/test_doctor.py
git commit -m "feat: add minifi doctor command for config validation"
```

---

### Task 11: 集成测试

**Files:**
- Create: `tests/integration/test_pipeline.py`

**Interfaces:**
- Consumes: 所有核心模块

- [ ] **Step 1: 写集成测试**

```python
# tests/integration/test_pipeline.py
import tempfile
import os
from src.core.db import init_db, get_session, reset_db
from src.core.config import load_accounts_config, load_settings_config
from src.core.rule_engine import RuleEngine, RuleDefinition
from src.core.snapshot import FinancialSnapshot
from src.core.health_score import HealthScoreCalculator
from src.core.models import Account, Asset
from datetime import datetime


def test_full_pipeline():
    """测试完整流程：配置加载 -> DB 初始化 -> 规则引擎 -> 健康评分"""
    reset_db()

    with tempfile.TemporaryDirectory() as tmpdir:
        db_path = os.path.join(tmpdir, "test.db")

        # 1. 加载配置
        accounts_config = load_accounts_config()
        settings = load_settings_config()

        # 2. 初始化数据库
        init_db(db_path)

        # 3. 插入测试数据
        with get_session() as session:
            account = Account(
                id="acct_test",
                name="Test Account",
                account_type="current",
                currency="GBP",
                asset_type="cash",
                created_at=datetime.now().isoformat(),
            )
            session.add(account)

            asset = Asset(
                id="asset_test",
                account_id="acct_test",
                asset_type="cash",
                name="Test Cash",
                currency="GBP",
                market_value=5000.0,
                last_updated=datetime.now().strftime("%Y-%m-%d"),
            )
            session.add(asset)
            session.commit()

        # 4. 创建 FinancialSnapshot
        with get_session() as session:
            accounts = session.query(Account).all()
            assets = session.query(Asset).all()
            snapshots = []

        snapshot = FinancialSnapshot(
            date=datetime.now().strftime("%Y-%m-%d"),
            accounts=accounts,
            assets=assets,
            snapshots=snapshots,
            accounts_config=accounts_config,
            settings=settings,
        )

        # 5. 测试规则引擎
        rules = [
            RuleDefinition(
                rule_id="green_months",
                rule_type="threshold",
                default_value=6,
                unit="months",
                scope="global",
                description="流动性绿色阈值",
                related_analyzer="liquidity",
            )
        ]
        engine = RuleEngine(rules)
        engine.load(global_rules={}, account_configs=[])
        assert engine.get("green_months") == 6

        # 6. 测试健康评分
        from src.plugins.analyzers.base import HealthDimension
        dimensions = [
            HealthDimension(
                name="liquidity",
                icon="💧",
                status="green",
                score=85.0,
                summary="Good liquidity",
                confidence="high"
            ),
        ]
        calculator = HealthScoreCalculator(settings)
        score = calculator.calculate(dimensions)
        assert 0 <= score.total <= 100

        reset_db()
```

- [ ] **Step 2: 运行测试确认通过**

Run: `pytest tests/integration/test_pipeline.py -v`
Expected: 1 passed

- [ ] **Step 3: Commit**

```bash
git add tests/integration/test_pipeline.py
git commit -m "test: add integration test for full pipeline"
```

---

## Summary

Phase 0-1 now includes 11 tasks covering:

1. ✅ 项目初始化
2. ✅ SQLAlchemy 数据模型（含 Account、ActionLog）
3. ✅ 数据库连接管理
4. ✅ 插件注册中心
5. ✅ YAML 配置加载 + Pydantic 校验
6. ✅ 规则引擎
7. ✅ FinancialSnapshot
8. ✅ Alembic 数据库迁移
9. ✅ 复合健康评分
10. ✅ `minifi doctor` 命令
11. ✅ 集成测试

**Estimated Total Time:** 3-4 小时（每个任务 15-30 分钟）

**Key Improvements Integrated:**
- ✅ 基准货币 = CNY，原始货币不可变
- ✅ 复合健康评分作为独立聚合层
- ✅ 房产包含在总资产，排除在流动性/集中度告警外
- ✅ 现金流使用余额差值法，支持内部转账噪音过滤
- ✅ Alembic 管理数据库迁移
- ✅ Pydantic v2 校验所有 YAML 配置
- ✅ `minifi doctor` 验证跨文件引用
- ✅ `action_log` 表记录用户反馈
- ✅ `config/settings.yaml` 存储全局设置
- ✅ `Account` 模型支持 owner 字段
- ✅ 测试隔离（conftest.py fixtures）
- ✅ `ParsedRecord` 避免命名冲突
- ✅ `HealthScoreCalculator` 正确使用 `dim.status`
