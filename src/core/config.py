from pathlib import Path

import yaml

from src.core.schemas import (
    AccountsConfig,
    AccountTypesConfig,
    AssetTypesConfig,
    CommoditiesConfig,
    LiabilityTypesConfig,
    ReportsConfig,
    RulesConfig,
    SettingsConfig,
)

CONFIG_DIR = Path(__file__).parent.parent.parent / "config"


def _load_yaml(path: Path) -> dict:
    with open(path) as f:
        return yaml.safe_load(f) or {}


def load_accounts_config(path: Path | None = None) -> AccountsConfig:
    config_path = path or CONFIG_DIR / "accounts.yml"
    data = _load_yaml(config_path)
    return AccountsConfig.model_validate(data)


def load_account_types_config(path: Path | None = None) -> AccountTypesConfig:
    config_path = path or CONFIG_DIR / "account_types.yml"
    data = _load_yaml(config_path)
    return AccountTypesConfig.model_validate(data)


def load_commodities_config(path: Path | None = None) -> CommoditiesConfig:
    config_path = path or CONFIG_DIR / "commodities.yml"
    data = _load_yaml(config_path)
    return CommoditiesConfig.model_validate(data)


def load_rules_config(path: Path | None = None) -> RulesConfig:
    config_path = path or CONFIG_DIR / "rules.yaml"
    data = _load_yaml(config_path)
    return RulesConfig.model_validate(data)


def load_reports_config(path: Path | None = None) -> ReportsConfig:
    config_path = path or CONFIG_DIR / "reports.yaml"
    data = _load_yaml(config_path)
    return ReportsConfig.model_validate(data)


def load_settings_config(path: Path | None = None) -> SettingsConfig:
    config_path = path or CONFIG_DIR / "settings.yaml"
    data = _load_yaml(config_path)
    return SettingsConfig.model_validate(data)


def load_asset_types_config(path: Path | None = None) -> AssetTypesConfig:
    config_path = path or CONFIG_DIR / "asset_types.yml"
    data = _load_yaml(config_path)
    return AssetTypesConfig.model_validate(data)


def load_liability_types_config(path: Path | None = None) -> LiabilityTypesConfig:
    config_path = path or CONFIG_DIR / "liability_types.yml"
    data = _load_yaml(config_path)
    return LiabilityTypesConfig.model_validate(data)
