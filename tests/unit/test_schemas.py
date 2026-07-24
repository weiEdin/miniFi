import pytest
from pydantic import ValidationError

from src.core.schemas import (
    AccountConfig,
    AccountsConfig,
    AssetTypeConfig,
    AssetTypesConfig,
    AccountTypeConfig,
    AccountTypesConfig,
    CommodityConfig,
    CommoditiesConfig,
    RuleDefinitionSchema,
    RulesConfig,
    SettingsConfig,
)


def test_account_config_valid():
    account = AccountConfig(
        name="Test Account",
        account_type="current",
        asset_type="cash",
        institution="Barclay",
        currency="GBP",
        balance=1000,
    )
    assert account.name == "Test Account"
    assert account.is_active is True


def test_accounts_config_dict_shaped():
    config = AccountsConfig(
        accounts={
            "acc_1": AccountConfig(
                name="A1",
                account_type="current",
                asset_type="cash",
                institution="",
                currency="GBP",
                balance=0,
            ),
        }
    )
    assert "acc_1" in config.accounts


def test_asset_type_config_includes_icon():
    at = AssetTypeConfig(name="Cash", icon="banknote", description="Cash deposits")
    assert at.negative is False


def test_asset_types_config_no_groups():
    cfg = AssetTypesConfig(
        asset_types={"cash": AssetTypeConfig(name="Cash", icon="banknote", description="x")}
    )
    assert not hasattr(cfg, "groups")


def test_account_type_config_links_asset_type():
    at = AccountTypeConfig(name="Current Account", asset_type="cash", description="daily")
    assert at.asset_type == "cash"


def test_commodity_config_required_fields():
    c = CommodityConfig(
        name="Gold", unit="oz", current_price=2350, currency="USD", description="Gold bullion"
    )
    assert c.current_price == 2350


def test_commodities_config_dict_keyed():
    cfg = CommoditiesConfig(
        commodities={
            "gold": CommodityConfig(
                name="Gold", unit="oz", current_price=2350, currency="USD", description="x"
            )
        }
    )
    assert "gold" in cfg.commodities


def test_rules_config_valid():
    rules = RulesConfig(
        dimensions={
            "liquidity": [
                RuleDefinitionSchema(
                    rule_id="green_months",
                    rule_type="threshold",
                    default_value=6,
                    unit="months",
                    scope="global",
                    description="Test",
                    related_analyzer="liquidity",
                )
            ]
        }
    )
    assert "liquidity" in rules.dimensions


def test_settings_config_defaults():
    settings = SettingsConfig()
    assert settings.base_currency == "CNY"
    assert settings.fx_provider == "frankfurter"


def test_settings_default_supported_currencies():
    s = SettingsConfig()
    assert s.supported_currencies == ["CNY", "USD", "GBP", "EUR", "JPY", "HKD"]


def test_settings_supported_currencies_uppercase_and_preserve_order():
    s = SettingsConfig(base_currency="usd", supported_currencies=["usd", "gbp", "cny"])
    assert s.supported_currencies == ["USD", "GBP", "CNY"]


def test_settings_supported_currencies_rejects_duplicate():
    with pytest.raises(ValidationError):
        SettingsConfig(base_currency="usd", supported_currencies=["usd", "USD", "gbp"])


def test_settings_supported_currencies_rejects_non_three_letter():
    with pytest.raises(ValidationError):
        SettingsConfig(supported_currencies=["US", "GBPX"])


def test_settings_supported_currencies_rejects_empty():
    with pytest.raises(ValidationError):
        SettingsConfig(supported_currencies=[])


def test_settings_base_currency_must_be_supported():
    with pytest.raises(ValidationError):
        SettingsConfig(base_currency="SGD", supported_currencies=["CNY", "USD"])


def test_settings_supported_currencies_round_trip():
    s = SettingsConfig(base_currency="GBP", supported_currencies=["GBP", "USD"])
    dumped = s.model_dump()
    assert dumped["supported_currencies"] == ["GBP", "USD"]
    reloaded = SettingsConfig.model_validate(dumped)
    assert reloaded.supported_currencies == ["GBP", "USD"]
