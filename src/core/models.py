from datetime import datetime

from sqlalchemy import Boolean, Column, Float, ForeignKey, Integer, String, Text, UniqueConstraint
from sqlalchemy.orm import DeclarativeBase, relationship


class Base(DeclarativeBase):
    pass


class Account(Base):
    __tablename__ = "accounts"

    id = Column(String, primary_key=True)
    name = Column(String, nullable=False)
    institution = Column(String, default="")
    country = Column(String, default="")
    account_type = Column(String, nullable=False)
    currency = Column(String, nullable=False, default="GBP")
    detail = Column(Text, default="")
    owner = Column(String, default="wei")
    is_active = Column(Boolean, nullable=False, default=True)
    account_number = Column(String, nullable=True, default="")
    sort_code = Column(String, nullable=True, default="")
    created_at = Column(String, nullable=False, default=lambda: datetime.now().isoformat())
    updated_at = Column(String, nullable=True)

    positions = relationship("Position", back_populates="account", cascade="all, delete-orphan")

    def __repr__(self):
        return f"<Account(id={self.id!r}, name={self.name!r})>"


class Position(Base):
    __tablename__ = "positions"

    id = Column(String, primary_key=True)
    account_id = Column(String, ForeignKey("accounts.id", ondelete="CASCADE"), nullable=False)
    name = Column(String, nullable=False)
    type = Column(String, nullable=False)  # "asset" or "liability"
    asset_type = Column(String, nullable=True)
    liability_type = Column(String, nullable=True)
    currency = Column(String, nullable=False, default="GBP")
    memo = Column(Text, default="")
    interest_rate = Column(Float, nullable=True)
    created_at = Column(String, nullable=False, default=lambda: datetime.now().isoformat())
    updated_at = Column(String, nullable=True)

    account = relationship("Account", back_populates="positions")
    history = relationship("PositionHistory", back_populates="position", cascade="all, delete-orphan")

    def __repr__(self):
        return f"<Position(id={self.id!r}, name={self.name!r})>"


class PositionHistory(Base):
    __tablename__ = "position_history"
    __table_args__ = (UniqueConstraint("position_id", "date"),)

    id = Column(String, primary_key=True)
    position_id = Column(String, ForeignKey("positions.id", ondelete="CASCADE"), nullable=False)
    value = Column(Float, nullable=False)
    date = Column(String, nullable=False)
    created_at = Column(String, default=lambda: datetime.now().isoformat())

    position = relationship("Position", back_populates="history")

    def __repr__(self):
        return f"<PositionHistory(id={self.id!r}, date={self.date!r})>"


class FxRate(Base):
    __tablename__ = "fx_rates"
    __table_args__ = (UniqueConstraint("date", "from_currency", "to_currency"),)

    id = Column(String, primary_key=True)
    date = Column(String, nullable=False)
    from_currency = Column(String, nullable=False)
    to_currency = Column(String, nullable=False)
    rate = Column(Float, nullable=False)

    def __repr__(self):
        return f"<FxRate(from={self.from_currency!r}, to={self.to_currency!r}, rate={self.rate})>"


class Document(Base):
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

    def __repr__(self):
        return f"<Document(id={self.id!r}, file_path={self.file_path!r})>"


class SourceRecord(Base):
    __tablename__ = "source_records"

    id = Column(String, primary_key=True)
    document_id = Column(String, ForeignKey("documents.id"), nullable=False)
    source_type = Column(String, nullable=False)
    raw_json = Column(Text, nullable=False)
    confidence = Column(Float)
    review_status = Column(String, default="pending")

    def __repr__(self):
        return f"<SourceRecord(id={self.id!r}, source_type={self.source_type!r})>"


class ActionLog(Base):
    __tablename__ = "action_log"

    id = Column(String, primary_key=True)
    date = Column(String, nullable=False)
    category = Column(String, nullable=False)
    subcategory = Column(String)
    account_id = Column(String, ForeignKey("accounts.id"))
    amount = Column(Float)
    currency = Column(String)
    description = Column(Text)
    related_asset_ids = Column(Text, default="[]")
    confidence = Column(Float, default=1.0)
    source = Column(String, default="manual")
    status = Column(String, default="pending")

    def __repr__(self):
        return f"<ActionLog(id={self.id!r}, category={self.category!r})>"


class SynchronizerConfig(Base):
    __tablename__ = "synchronizer_config"

    id = Column(String, primary_key=True)
    name = Column(String, nullable=False)
    provider = Column(String, nullable=False)
    token = Column(String, nullable=False)
    query_id = Column(String, nullable=False)
    url = Column(String, nullable=False)
    account_id = Column(String, ForeignKey("accounts.id"), nullable=True)
    account_name = Column(String, nullable=True)
    is_active = Column(Boolean, nullable=False, default=True)
    last_sync_at = Column(String, nullable=True)
    last_sync_status = Column(String, nullable=True)
    last_sync_error = Column(Text, nullable=True)
    cached_reference_code = Column(String, nullable=True)
    cached_reference_code_expires_at = Column(String, nullable=True)
    created_at = Column(String, nullable=False, default=lambda: datetime.now().isoformat())
    updated_at = Column(String, nullable=True)

    def __repr__(self):
        return f"<SynchronizerConfig(id={self.id!r}, name={self.name!r}, provider={self.provider!r})>"


class SyncHistory(Base):
    __tablename__ = "sync_history"

    id = Column(String, primary_key=True)
    synchronizer_id = Column(String, ForeignKey("synchronizer_config.id"), nullable=False)
    synced_at = Column(String, nullable=False)
    account_id = Column(String, nullable=True)
    account_name = Column(String, nullable=True)
    positions_count = Column(Integer, default=0)
    created_count = Column(Integer, default=0)
    updated_count = Column(Integer, default=0)
    deleted_count = Column(Integer, default=0)
    positions_summary = Column(Text, nullable=True)

    def __repr__(self):
        return f"<SyncHistory(id={self.id!r}, synced_at={self.synced_at!r})>"
