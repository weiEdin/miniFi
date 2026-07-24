import pytest
import tempfile
import shutil
from pathlib import Path
from src.core.write_layer import WriteLayer


def test_write_rule_type():
    # Setup temp config dir
    temp_dir = tempfile.mkdtemp()
    try:
        # Create minimal rules.yaml
        rules_file = Path(temp_dir) / "rules.yaml"
        rules_file.write_text("dimensions:\n  liquidity: []\n")

        result = WriteLayer.write_rule_type(
            rule_id="test_rule",
            data={
                "rule_type": "threshold",
                "unit": "currency",
                "default_value": 100,
                "description": "Test rule",
                "related_analyzer": "liquidity",
            },
            config_dir=temp_dir,
        )
        assert result == "test_rule"

        # Verify file was updated
        content = rules_file.read_text()
        assert "test_rule" in content
    finally:
        shutil.rmtree(temp_dir)


def test_write_rule_instance():
    temp_dir = tempfile.mkdtemp()
    try:
        accounts_file = Path(temp_dir) / "accounts.yaml"
        accounts_file.write_text("accounts:\n  - id: test_account\n    name: Test\n")

        result = WriteLayer.write_rule_instance(
            account_id="test_account",
            rule_id="balance_below",
            value=500,
            config_dir=temp_dir,
        )
        assert result is not None

        content = accounts_file.read_text()
        assert "balance_below: 500" in content
    finally:
        shutil.rmtree(temp_dir)
