from datetime import datetime, timezone

from src.reports.alerts import Alert


class WeeklyCheckReport:
    def __init__(self, rules: dict):
        self.rules = rules

    def generate(
        self, accounts: list, snapshots: list, alerts: list
    ) -> str:
        sections = [
            self._header(),
            self._accounts_needing_update(accounts, snapshots),
            self._cash_positions(snapshots),
            self._alerts_summary(alerts),
            self._action_items(alerts),
        ]
        return "\n\n".join(s for s in sections if s)

    def _header(self) -> str:
        now = datetime.now(timezone.utc)
        return f"# Weekly Check Report\n\n**Date:** {now.strftime('%Y-%m-%d')}"

    def _accounts_needing_update(
        self, accounts: list, snapshots: list
    ) -> str:
        stale_days = self.rules.get("stale_days", {})
        default_days = stale_days.get("default", 30)
        now = datetime.now(timezone.utc)

        stale_accounts = []
        for account in accounts:
            max_days = stale_days.get(account.id, default_days)
            account_snapshots = [
                s
                for s in snapshots
                if s.asset_id
                in [a.id for a in (account.assets or [])]
            ]
            if not account_snapshots:
                stale_accounts.append(
                    (account, "No snapshots recorded")
                )
                continue

            most_recent = max(account_snapshots, key=lambda s: s.date)
            try:
                last_date = datetime.fromisoformat(
                    most_recent.date.replace("Z", "+00:00")
                )
                if last_date.tzinfo is None:
                    last_date = last_date.replace(tzinfo=timezone.utc)
                days_since = (now - last_date).days
                if days_since > max_days:
                    stale_accounts.append(
                        (account, f"{days_since} days since last update")
                    )
            except (ValueError, TypeError):
                stale_accounts.append(
                    (account, "Unable to parse snapshot date")
                )

        if not stale_accounts:
            return ""

        lines = ["## Accounts Needing Update\n"]
        for account, reason in stale_accounts:
            lines.append(f"- **{account.name}** ({account.id}): {reason}")
        return "\n".join(lines)

    def _cash_positions(self, snapshots: list) -> str:
        if not snapshots:
            return ""

        totals: dict[str, float] = {}
        for snap in snapshots:
            if snap.market_value is not None:
                totals[snap.currency] = (
                    totals.get(snap.currency, 0) + snap.market_value
                )

        if not totals:
            return ""

        lines = ["## Cash Positions\n"]
        for currency, total in sorted(totals.items()):
            lines.append(f"- **{currency}:** {total:,.2f}")
        return "\n".join(lines)

    def _alerts_summary(self, alerts: list) -> str:
        if not alerts:
            return ""

        by_severity: dict[str, list[Alert]] = {}
        for alert in alerts:
            by_severity.setdefault(alert.severity, []).append(alert)

        lines = ["## Alerts Summary\n"]
        lines.append(f"**Total alerts:** {len(alerts)}\n")
        for severity in ["critical", "warning", "info"]:
            alert_list = by_severity.get(severity, [])
            if alert_list:
                lines.append(f"### {severity.title()} ({len(alert_list)})")
                for alert in alert_list:
                    lines.append(f"- [{alert.category}] {alert.message}")
                lines.append("")
        return "\n".join(lines)

    def _action_items(self, alerts: list) -> str:
        if not alerts:
            return ""

        priority_order = {"critical": 0, "warning": 1, "info": 2}
        sorted_alerts = sorted(
            alerts, key=lambda a: priority_order.get(a.severity, 3)
        )
        top = sorted_alerts[:3]

        lines = ["## Action Items\n"]
        for i, alert in enumerate(top, 1):
            lines.append(f"{i}. **[{alert.severity.upper()}]** {alert.message}")
        return "\n".join(lines)
