from abc import ABC, abstractmethod
from datetime import date
from typing import Any


class AssetBase(ABC):
    asset_type_id: str = ""
    asset_type_name: str = ""

    @abstractmethod
    def get_balance(self, as_of: date) -> float:
        pass

    @abstractmethod
    def get_holdings(self, as_of: date) -> list[dict[str, Any]]:
        pass

    @abstractmethod
    def get_liquidity_tier(self) -> str:
        pass
