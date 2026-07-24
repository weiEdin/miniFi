from dataclasses import dataclass, field
from datetime import datetime, timezone

try:
    from src.core.models import Account, AssetSnapshot
except ImportError:
    # Refactored: AssetSnapshot removed. Report module kept importable for transition.
    Account = None
    AssetSnapshot = None


@dataclass
class Alert:
    severity: str  # "critical", "warning", "info"
    category: str  # "balance_low", "stale_account", "large_change", "upcoming_payment"
    account_id: str
    message: str
    details: dict = field(default_factory=dict)
    timestamp: str = ""


class AlertEngine:
    def __init__(self, rules: dict):
        self.rules = rules

    def check_all(
        self, accounts: list[Account], snapshots: list[AssetSnapshot]
    ) -> list[Alert]:
        alerts: list[Alert] = []
        alerts.extend(self._check_low_balances(accounts, snapshots))
        alerts.extend(self._check_stale_accounts(accounts, snapshots))
        alerts.extend(self._check_large_changes(snapshots))
        return alerts

    def _check_low_balances(
        self, accounts: list[Account], snapshots: list[AssetSnapshot]
    ) -> list[Alert]:
        alerts: list[Alert] = []
        balance_below = self.rules.get("balance_below", {})
        default_threshold = self.rules.get("default_balance_below", 0)

        for account in accounts:
            threshold = balance_below.get(account.id, default_threshold)
            if threshold <= 0:
                continue

            total_balance = sum(
                s.market_value or 0
                for s in snapshots
                if s.asset_id in [a.id for a in (account.assets or [])]
            )

            if total_balance < threshold:
                if total_balance < threshold * 0.5:
                    severity = "critical"
                else:
                    severity = "warning"
                alerts.append(Alert(
                    severity=severity,
                    category="balance_low",
                    account_id=account.id,
                    message=(
                        f"Balance {total_balance:.2f} below"
                        f" threshold {threshold:.2f}"
                    ),
                    details={
                        "balance": total_balance,
                        "threshold": threshold,
                        "currency": account.currency,
                    },
                    timestamp=datetime.now(timezone.utc).isoformat(),
                ))

        return alerts

    def _check_stale_accounts(
        self, accounts: list[Account], snapshots: list[AssetSnapshot]
    ) -> list[Alert]:
        alerts: list[Alert] = []
        stale_days = self.rules.get("stale_days", {})
        default_days = stale_days.get("default", 30)
        now = datetime.now(timezone.utc)

        for account in accounts:
            max_days = stale_days.get(account.id, default_days)

            account_snapshots = [
                s for s in snapshots
                if s.asset_id in [
                    a.id for a in (account.assets or [])
                ]
            ]
            if not account_snapshots:
                if account.created_at:
                    try:
                        created = datetime.fromisoformat(
                            account.created_at.replace("Z", "+00:00")
                        )
                        days_old = (now - created).days
                        if days_old > max_days:
                            alerts.append(Alert(
                                severity="warning",
                                category="stale_account",
                                account_id=account.id,
                                message=(
                                    f"Account has no snapshots and is"
                                    f" {days_old} days old"
                                    f" (threshold: {max_days})"
                                ),
                                details={
                                    "days_old": days_old,
                                    "threshold": max_days,
                                },
                                timestamp=now.isoformat(),
                            ))
                    except (ValueError, TypeError):
                        pass
                continue

            most_recent = max(
                account_snapshots, key=lambda s: s.date
            )
            try:
                last_date = datetime.fromisoformat(
                    most_recent.date.replace("Z", "+00:00")
                )
                if last_date.tzinfo is None:
                    last_date = last_date.replace(tzinfo=timezone.utc)
                days_since = (now - last_date).days
                if days_since > max_days:
                    alerts.append(Alert(
                        severity="warning",
                        category="stale_account",
                        account_id=account.id,
                        message=(
                            f"Last update {days_since} days ago"
                            f" (threshold: {max_days})"
                        ),
                        details={
                            "last_update": most_recent.date,
                            "days_since_update": days_since,
                            "threshold": max_days,
                        },
                        timestamp=now.isoformat(),
                    ))
            except (ValueError, TypeError):
                pass

        return alerts

    def _check_large_changes(
        self, snapshots: list[AssetSnapshot]
    ) -> list[Alert]:
        alerts: list[Alert] = []
        threshold_pct = self.rules.get("change_threshold_pct", 20)

        snapshots_by_asset: dict[str, list[AssetSnapshot]] = {}
        for s in snapshots:
            snapshots_by_asset.setdefault(s.asset_id, []).append(s)

        for asset_id, asset_snapshots in snapshots_by_asset.items():
            sorted_snaps = sorted(
                asset_snapshots, key=lambda s: s.date
            )
            if len(sorted_snaps) < 2:
                continue

            prev = sorted_snaps[-2]
            curr = sorted_snaps[-1]

            if not prev.market_value or prev.market_value == 0:
                continue

            change_pct = abs(
                (curr.market_value - prev.market_value)
                / prev.market_value * 100
            )

            if change_pct > threshold_pct:
                if change_pct > threshold_pct * 2:
                    severity = "critical"
                else:
                    severity = "warning"
                alerts.append(Alert(
                    severity=severity,
                    category="large_change",
                    account_id=curr.asset_id,
                    message=(
                        f"Asset value changed {change_pct:.1f}%"
                        f" (threshold: {threshold_pct}%)"
                    ),
                    details={
                        "asset_id": asset_id,
                        "previous_value": prev.market_value,
                        "current_value": curr.market_value,
                        "change_pct": round(change_pct, 1),
                        "threshold_pct": threshold_pct,
                        "previous_date": prev.date,
                        "current_date": curr.date,
                    },
                    timestamp=datetime.now(timezone.utc).isoformat(),
                ))

        return alerts
