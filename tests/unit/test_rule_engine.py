import pytest

from src.core.rule_engine import RuleDefinition, RuleEngine


def _make_rules():
    return {
        "green_months": RuleDefinition(
            rule_id="green_months",
            rule_type="threshold",
            default_value=6,
            unit="months",
            scope="global",
            description="Green threshold",
            related_analyzer="liquidity",
        ),
        "yellow_months": RuleDefinition(
            rule_id="yellow_months",
            rule_type="threshold",
            default_value=3,
            unit="months",
            scope="global",
            description="Yellow threshold",
            related_analyzer="liquidity",
        ),
        "balance_below": RuleDefinition(
            rule_id="balance_below",
            rule_type="threshold",
            default_value=300,
            unit="currency",
            scope="account",
            description="Balance alert",
            related_analyzer="alerts",
        ),
    }


def test_get_default_value():
    engine = RuleEngine()
    engine.load(_make_rules())
    assert engine.get("green_months") == 6


def test_get_unknown_rule_raises():
    engine = RuleEngine()
    engine.load(_make_rules())
    with pytest.raises(ValueError, match="Unknown rule_id"):
        engine.get("nonexistent")


def test_account_override():
    engine = RuleEngine()
    engine.load(
        _make_rules(),
        account_overrides={"acct_001": {"balance_below": 500}},
    )
    assert engine.get("balance_below", "acct_001") == 500
    assert engine.get("balance_below", "acct_002") == 300


def test_nested_path_override():
    engine = RuleEngine()
    rules = _make_rules()
    rules["alerts.balance_below"] = RuleDefinition(
        rule_id="alerts.balance_below",
        rule_type="threshold",
        default_value=300,
        unit="currency",
        scope="account",
        description="Nested balance alert",
        related_analyzer="alerts",
    )
    engine.load(
        rules,
        account_overrides={"acct_001": {"alerts": {"balance_below": 1000}}},
    )
    assert engine.get("alerts.balance_below", "acct_001") == 1000


def test_get_analyzer_rules():
    engine = RuleEngine()
    engine.load(_make_rules())
    liquidity_rules = engine.get_analyzer_rules("liquidity")
    assert len(liquidity_rules) == 2
    assert "green_months" in liquidity_rules
    assert "yellow_months" in liquidity_rules
