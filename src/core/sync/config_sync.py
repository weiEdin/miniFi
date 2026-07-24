from dataclasses import dataclass
from datetime import datetime

from src.core.config import load_accounts_config
from src.core.db import get_session
from src.core.models import Account


@dataclass
class SyncResult:
    created: int
    updated: int
    unchanged: int


class ConfigSync:
    def sync_accounts(self) -> SyncResult:
        accounts_config = load_accounts_config()
        created = 0
        updated = 0
        unchanged = 0

        with get_session() as session:
            # refactored: accounts is now dict[str, AccountConfig]; AccountConfig no
            # longer carries id/owner/country/domain/role fields.
            for acc_id, acc_config in accounts_config.accounts.items():
                existing = session.get(Account, acc_id)

                if existing:
                    if existing.name != acc_config.name:
                        existing.name = acc_config.name
                        updated += 1
                    else:
                        unchanged += 1
                else:
                    session.add(Account(
                        id=acc_id,
                        name=acc_config.name,
                        institution=acc_config.institution,
                        country="",
                        account_type=acc_config.account_type,
                        currency=acc_config.currency,
                        asset_type=acc_config.asset_type,
                        balance=acc_config.balance,
                        is_active=acc_config.is_active,
                        owner="wei",
                        created_at=datetime.now().isoformat()
                    ))
                    created += 1

        return SyncResult(created=created, updated=updated, unchanged=unchanged)

    def get_sync_status(self) -> dict:
        accounts_config = load_accounts_config()

        with get_session() as session:
            db_count = session.query(Account).count()

        return {
            "last_sync": datetime.now().isoformat(),
            "yaml_count": len(accounts_config.accounts),
            "account_count": db_count
        }
