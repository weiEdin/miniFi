import re
from typing import Any, Literal

from pydantic import BaseModel, Field, field_validator, model_validator


class AccountConfig(BaseModel):
    name: str
    account_type: str
    asset_type: str
    institution: str
    currency: str
    balance: float
    liability_type: str | None = None
    market_value: float | None = None
    mortgage_amount: float | None = None
    is_active: bool = True


class AccountsConfig(BaseModel):
    accounts: dict[str, AccountConfig]


class AccountTypeConfig(BaseModel):
    name: str
    asset_type: str
    description: str


class AccountTypesConfig(BaseModel):
    account_types: dict[str, AccountTypeConfig]


class CommodityConfig(BaseModel):
    name: str
    unit: str
    current_price: float
    currency: str
    description: str


class CommoditiesConfig(BaseModel):
    commodities: dict[str, CommodityConfig]


class RuleDefinitionSchema(BaseModel):
    rule_id: str
    rule_type: str
    default_value: Any
    unit: str
    scope: str
    description: str
    related_analyzer: str


class TransferMatchingRule(BaseModel):
    name: str
    conditions: dict[str, Any] = {}
    auto_match: bool = False


class TransferMatchingConfig(BaseModel):
    enabled: bool = True
    rules: list[TransferMatchingRule] = []


class AlertConfig(BaseModel):
    balance_below: dict[str, float] = {}
    stale_days: dict[str, int] = {}
    change_threshold_pct: float = 20


class RulesConfig(BaseModel):
    transfer_matching: TransferMatchingConfig = TransferMatchingConfig()
    dimensions: dict[str, list[RuleDefinitionSchema]] = {}
    alerts: AlertConfig = AlertConfig()


class ReportFilter(BaseModel):
    field: str
    op: Literal["==", "!=", ">", "<", ">=", "<="]
    value: Any


class ReportSection(BaseModel):
    id: str
    title: str
    analyzer_id: str
    filter: ReportFilter | None = None


class ReportTemplate(BaseModel):
    id: str
    name: str
    sections: list[ReportSection]


class ReportsConfig(BaseModel):
    templates: list[ReportTemplate]


class HealthScoreWeights(BaseModel):
    liquidity: float = 0.25
    cashflow: float = 0.15
    debt: float = 0.15
    concentration: float = 0.15
    staleness: float = 0.15
    action: float = 0.15


class HealthScoreStatusWeights(BaseModel):
    green: float = 85.0
    yellow: float = 55.0
    red: float = 20.0


class HealthScoreConfig(BaseModel):
    weights: HealthScoreWeights = HealthScoreWeights()
    status_weights: HealthScoreStatusWeights = HealthScoreStatusWeights()


class AssetTypeConfig(BaseModel):
    name: str
    icon: str
    description: str
    negative: bool = False


class AssetTypesConfig(BaseModel):
    asset_types: dict[str, AssetTypeConfig]


class LiabilityTypeConfig(BaseModel):
    name: str
    icon: str
    description: str
    negative: bool = True


class LiabilityTypesConfig(BaseModel):
    liability_types: dict[str, LiabilityTypeConfig]


class SettingsConfig(BaseModel):
    base_currency: str = Field(default="CNY", pattern=r"^[A-Z]{3}$")
    supported_currencies: list[str] = Field(
        default_factory=lambda: ["CNY", "USD", "GBP", "EUR", "JPY", "HKD"]
    )
    fx_provider: str = "frankfurter"
    preferred_language: str = Field(default="en", pattern=r"^(en|zh)$")
    health_score: HealthScoreConfig = HealthScoreConfig()
    transfer_matching: TransferMatchingConfig = TransferMatchingConfig()

    @field_validator("base_currency", mode="before")
    @classmethod
    def _uppercase_base(cls, v: str) -> str:
        return v.upper() if isinstance(v, str) else v

    @field_validator("supported_currencies")
    @classmethod
    def _validate_currencies(cls, v: list[str]) -> list[str]:
        if not v:
            raise ValueError("supported_currencies must not be empty")
        seen: set[str] = set()
        out: list[str] = []
        for c in v:
            c = c.upper()
            if not re.fullmatch(r"[A-Z]{3}", c):
                raise ValueError(f"invalid currency code: {c!r}")
            if c in seen:
                raise ValueError(f"duplicate currency code: {c!r}")
            seen.add(c)
            out.append(c)
        return out

    @model_validator(mode="after")
    def _base_must_be_supported(self) -> "SettingsConfig":
        if self.base_currency not in self.supported_currencies:
            raise ValueError(
                f"base_currency {self.base_currency!r} must be one of supported_currencies"
            )
        return self
