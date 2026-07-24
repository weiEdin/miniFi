class PaymentPipelineMonitor:
    def __init__(self, rules: dict):
        self.rules = rules

    def check_pipeline(self, accounts: list, snapshots: list) -> dict:
        """Check GBP payment pipeline status.

        Returns dict with:
        - barclays: {balance, minimum, headroom, status}
        - chase: {balance, buffer_target, can_top_up}
        - overall_status: "green" | "yellow" | "red"
        - alerts: list of alert messages
        """
        gbp_rules = self.rules.get("cushion", {}).get("gbp", {})
        barclays_min = gbp_rules.get("barclays_min", 300)
        chase_buffer = gbp_rules.get("chase_buffer", 500)

        barclays_balance = 0.0
        chase_balance = 0.0

        for acct in accounts:
            name = acct.get("name", "")
            acct_id = acct.get("id", "")
            balance = self._get_latest_balance(acct_id, snapshots)
            if "barclays" in name.lower():
                barclays_balance = balance
            elif "chase" in name.lower():
                chase_balance = balance

        barclays_headroom = barclays_balance - barclays_min
        can_top_up = chase_balance >= chase_buffer and barclays_headroom < 0

        if barclays_balance >= barclays_min:
            barclays_status = "green"
        elif can_top_up:
            barclays_status = "yellow"
        else:
            barclays_status = "red"

        overall_status = barclays_status

        alerts = []
        if barclays_headroom < 0:
            shortfall = abs(barclays_headroom)
            alerts.append(
                f"Barclays balance £{barclays_balance:.2f} is £{shortfall:.2f} "
                f"below minimum £{barclays_min:.2f}"
            )
            if can_top_up:
                alerts.append(
                    f"Chase can top up Barclays "
                    f"(Chase buffer £{chase_balance:.2f} >= target £{chase_buffer:.2f})"
                )
            else:
                alerts.append(
                    f"Chase cannot top up "
                    f"(balance £{chase_balance:.2f} < buffer target £{chase_buffer:.2f})"
                )

        return {
            "barclays": {
                "balance": barclays_balance,
                "minimum": barclays_min,
                "headroom": round(barclays_headroom, 2),
                "status": barclays_status,
            },
            "chase": {
                "balance": chase_balance,
                "buffer_target": chase_buffer,
                "can_top_up": can_top_up,
            },
            "overall_status": overall_status,
            "alerts": alerts,
        }

    def _get_latest_balance(self, account_id: str, snapshots: list) -> float:
        """Get most recent balance for an account."""
        account_snapshots = [
            s for s in snapshots if s.get("account_id") == account_id
        ]
        if not account_snapshots:
            return 0.0

        latest = max(account_snapshots, key=lambda s: s.get("date", ""))
        return latest.get("balance", 0.0)
