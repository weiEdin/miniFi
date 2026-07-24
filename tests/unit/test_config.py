import pytest
from pathlib import Path
from pydantic import ValidationError

from src.core.config import (
    load_accounts_config,
    load_reports_config,
    load_rules_config,
    load_settings_config,
)

CONFIG_DIR = Path(__file__).parent.parent.parent / "config"


def test_load_accounts_config():
    config = load_accounts_config()
    assert len(config.accounts) > 0


def test_load_rules_config():
    config = load_rules_config()
    assert config.transfer_matching.enabled is True
    assert "liquidity" in config.dimensions


def test_load_reports_config():
    config = load_reports_config()
    assert len(config.templates) > 0
    assert config.templates[0].id == "weekly_checkup"


def test_load_settings_config():
    config = load_settings_config()
    assert config.base_currency == "GBP"
    assert config.health_score.weights.liquidity == 0.25
