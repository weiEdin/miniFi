import pytest
from src.core.rule_engine import RuleEngine


def test_rule_engine_loads_from_config():
    engine = RuleEngine()
    engine.load_from_config()
    assert len(engine._rules) > 0


def test_rule_engine_get_default_value():
    engine = RuleEngine()
    engine.load_from_config()
    value = engine.get("green_months")
    assert value == 6  # default from rules.yaml


def test_rule_engine_get_account_override():
    engine = RuleEngine()
    engine.load_from_config()
    # acct_barclays has balance_below: 300 in accounts.yaml
    value = engine.get("alerts.balance_below", "acct_barclays")
    assert value == 300
