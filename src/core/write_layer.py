# TODO: rewrite for new data model — old Asset/AssetSnapshot/PropertyValuation/RentalTransaction models removed
import uuid
from datetime import datetime
from hashlib import sha256
from pathlib import Path

import yaml

from src.core.config import load_accounts_config
from src.core.db import get_session


class WriteLayer:
    @staticmethod
    def write_asset_snapshot(
        account_id: str,
        asset_type: str,
        name: str,
        currency: str,
        value: float,
        confidence: str = "estimated",
        source_file: str | None = None,
    ) -> str:
        # TODO: rewrite for new data model — old Asset/AssetSnapshot models removed
        raise NotImplementedError(
            "refactored — old asset/snapshot models removed"
        )

    @staticmethod
    def write_property_valuation(
        property_id: str,
        estimated_value: float,
        confidence: str = "estimated",
        source: str = "manual",
        notes: str | None = None,
    ) -> str:
        # TODO: rewrite for new data model — old PropertyValuation model removed
        raise NotImplementedError(
            "refactored — old asset/snapshot models removed"
        )

    @staticmethod
    def write_rental_transaction(
        property_id: str,
        date: str,
        tx_type: str,
        category: str,
        amount: float,
        currency: str = "GBP",
        description: str | None = None,
    ) -> str:
        # TODO: rewrite for new data model — old RentalTransaction model removed
        raise NotImplementedError(
            "refactored — old asset/snapshot models removed"
        )

    @staticmethod
    def _hash_file(file_path: str) -> str:
        with open(file_path, "rb") as f:
            return sha256(f.read()).hexdigest()

    @staticmethod
    def write_rule_type(rule_id: str, data: dict, config_dir: str = "config") -> str:
        """Create or update rule type in rules.yaml."""
        rules_file = Path(config_dir) / "rules.yaml"

        with open(rules_file, "r") as f:
            config = yaml.safe_load(f) or {}

        if "dimensions" not in config:
            config["dimensions"] = {}

        # Find or create the dimension
        related_analyzer = data.get("related_analyzer", "general")
        if related_analyzer not in config["dimensions"]:
            config["dimensions"][related_analyzer] = []

        # Find existing rule or add new
        rules = config["dimensions"][related_analyzer]
        found = False
        for i, rule in enumerate(rules):
            if rule.get("rule_id") == rule_id:
                rules[i].update(data)
                found = True
                break

        if not found:
            data["rule_id"] = rule_id
            rules.append(data)

        with open(rules_file, "w") as f:
            yaml.dump(config, f, default_flow_style=False, allow_unicode=True)

        return rule_id

    @staticmethod
    def delete_rule_type(rule_id: str, config_dir: str = "config") -> bool:
        """Delete rule type from rules.yaml."""
        rules_file = Path(config_dir) / "rules.yaml"

        with open(rules_file, "r") as f:
            config = yaml.safe_load(f) or {}

        for dimension, rules in config.get("dimensions", {}).items():
            for i, rule in enumerate(rules):
                if rule.get("rule_id") == rule_id:
                    rules.pop(i)
                    if not rules:
                        del config["dimensions"][dimension]
                    with open(rules_file, "w") as f:
                        yaml.dump(config, f, default_flow_style=False, allow_unicode=True)
                    return True

        return False

    @staticmethod
    def write_rule_instance(
        account_id: str, rule_id: str, value: float, config_dir: str = "config"
    ) -> str:
        """Create or update rule instance in accounts.yaml."""
        accounts_file = Path(config_dir) / "accounts.yaml"

        with open(accounts_file, "r") as f:
            config = yaml.safe_load(f) or {}

        if "accounts" not in config:
            config["accounts"] = []

        # Find the account
        for account in config["accounts"]:
            if account.get("id") == account_id:
                if "rules" not in account:
                    account["rules"] = {}
                account["rules"][rule_id] = value
                break

        with open(accounts_file, "w") as f:
            yaml.dump(config, f, default_flow_style=False, allow_unicode=True)

        return f"{account_id}_{rule_id}"

    @staticmethod
    def delete_rule_instance(
        account_id: str, rule_id: str, config_dir: str = "config"
    ) -> bool:
        """Delete rule instance from accounts.yaml."""
        accounts_file = Path(config_dir) / "accounts.yaml"

        with open(accounts_file, "r") as f:
            config = yaml.safe_load(f) or {}

        for account in config.get("accounts", []):
            if account.get("id") == account_id:
                if "rules" in account and rule_id in account["rules"]:
                    del account["rules"][rule_id]
                    with open(accounts_file, "w") as f:
                        yaml.dump(config, f, default_flow_style=False, allow_unicode=True)
                    return True

        return False
