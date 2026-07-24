# TODO: rewrite for new data model — old Asset/AssetSnapshot models removed
from datetime import datetime

from src.core.config import load_accounts_config, load_settings_config
from src.core.db import get_session
from src.core.models import Account
from src.core.rule_engine import RuleEngine
from src.core.snapshot import FinancialSnapshot


class SnapshotBuilder:
    def build_snapshot(self, date: str | None = None) -> FinancialSnapshot:
        if date is None:
            date = datetime.now().strftime("%Y-%m-%d")

        with get_session() as session:
            accounts = session.query(Account).all()
            for obj in accounts:
                session.expunge(obj)

        accounts_config = load_accounts_config()
        settings = load_settings_config()

        rule_engine = RuleEngine()
        rule_engine.load_from_config()

        # TODO: assets/snapshots lists are now empty — old models removed
        return FinancialSnapshot(
            date=date,
            accounts=accounts,
            assets=[],
            snapshots=[],
            accounts_config=accounts_config,
            settings=settings,
            rule_engine=rule_engine,
        )