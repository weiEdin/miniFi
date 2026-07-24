# TODO: rewrite for new data model — old Asset/AssetSnapshot models removed
from __future__ import annotations

from dataclasses import dataclass, field
from typing import TYPE_CHECKING, Any

from src.core.schemas import AccountsConfig, SettingsConfig

if TYPE_CHECKING:
    from src.core.rule_engine import RuleEngine


@dataclass
class FinancialSnapshot:
    date: str
    accounts: list[Any]
    assets: list[Any]
    snapshots: list[Any]
    accounts_config: AccountsConfig
    settings: SettingsConfig
    base_currency: str = field(init=False)
    rule_engine: "RuleEngine | None" = None

    def __post_init__(self):
        self.base_currency = self.settings.base_currency

    def get_assets_by_account(self, account_id: str) -> list[Any]:
        # TODO: rewrite for new data model
        return []

    def get_assets_by_type(self, asset_type: str) -> list[Any]:
        # TODO: rewrite for new data model
        return []

    def get_total_net_worth(self) -> float:
        # TODO: rewrite for new data model — assets no longer tracked separately
        return 0.0

    def get_snapshot_for_asset(self, asset_id: str, date: str) -> Any | None:
        # TODO: rewrite for new data model
        return None