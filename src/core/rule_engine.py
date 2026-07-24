from dataclasses import dataclass
from typing import Any


@dataclass
class RuleDefinition:
    rule_id: str
    rule_type: str
    default_value: Any
    unit: str
    scope: str
    description: str
    related_analyzer: str


class RuleEngine:
    def __init__(self):
        self._rules: dict[str, RuleDefinition] = {}
        self._overrides: dict[str, dict[str, Any]] = {}

    def load_from_config(self) -> None:
        """Load rules from YAML configuration files."""
        from src.core.config import load_rules_config, load_accounts_config

        # Load rule types from rules.yaml
        rules_config = load_rules_config()
        for dimension_rules in rules_config.dimensions.values():
            for rule in dimension_rules:
                self._rules[rule.rule_id] = RuleDefinition(
                    rule_id=rule.rule_id,
                    rule_type=rule.rule_type,
                    default_value=rule.default_value,
                    unit=rule.unit,
                    scope=rule.scope,
                    description=rule.description,
                    related_analyzer=rule.related_analyzer,
                )

        # Load rule instances (account overrides) from accounts.yaml
        # refactored: accounts is now dict[str, AccountConfig]; AccountConfig no longer
        # carries a `rules` field — old per-account rules feature removed.
        accounts_config = load_accounts_config()
        for account_id, account in accounts_config.accounts.items():
            rules = getattr(account, "rules", None)
            if not rules:
                continue
            alerts = getattr(rules, "alerts", None)
            if alerts is not None:
                if alerts.balance_below is not None:
                    self._overrides.setdefault(account_id, {})
                    self._overrides[account_id]["alerts.balance_below"] = (
                        alerts.balance_below
                    )
                if alerts.balance_critical is not None:
                    self._overrides.setdefault(account_id, {})
                    self._overrides[account_id]["alerts.balance_critical"] = (
                        alerts.balance_critical
                    )
            if getattr(rules, "staleness_days", None) is not None:
                self._overrides.setdefault(account_id, {})
                self._overrides[account_id]["staleness_days"] = rules.staleness_days

    def _get_nested_value(self, data: dict, path: str) -> Any:
        parts = path.split(".")
        current = data
        for part in parts:
            if isinstance(current, dict) and part in current:
                current = current[part]
            else:
                return None
        return current

    def load(
        self,
        global_rules: dict[str, RuleDefinition],
        account_overrides: dict[str, dict[str, Any]] | None = None,
    ) -> None:
        self._rules = global_rules
        self._overrides = account_overrides or {}

    def get(self, rule_id: str, account_id: str | None = None) -> Any:
        if rule_id not in self._rules:
            raise ValueError(f"Unknown rule_id: {rule_id}")
        rule = self._rules[rule_id]
        if account_id and account_id in self._overrides:
            override = self._get_nested_value(self._overrides[account_id], rule_id)
            if override is not None:
                return override
        return rule.default_value

    def get_analyzer_rules(self, analyzer_id: str) -> dict[str, RuleDefinition]:
        return {
            rule_id: rule
            for rule_id, rule in self._rules.items()
            if rule.related_analyzer == analyzer_id
        }

    def get_all_rules(self) -> dict[str, RuleDefinition]:
        return dict(self._rules)
