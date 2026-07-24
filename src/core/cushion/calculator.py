class SafetyCushionCalculator:
    def __init__(self, rules: dict):
        self.rules = rules

    def calculate_rmb(self, cash_balances: list, monthly_expenses: float) -> dict:
        """Calculate RMB safety cushion in months.

        Returns dict with:
        - total_cash: total RMB cash
        - monthly_expenses: configured monthly expenses
        - months_covered: total_cash / monthly_expenses
        - target_months: from rules (default 6)
        - gap: how much more cash needed to reach target
        - status: "green" if months_covered >= target, else "red"
        """
        rmb_rules = self.rules.get("cushion", {}).get("rmb", {})
        target_months = rmb_rules.get("target_months", 6)
        expenses = rmb_rules.get("monthly_expenses", monthly_expenses)

        total_cash = sum(cash_balances)

        if expenses > 0:
            months_covered = total_cash / expenses
        else:
            months_covered = 0.0

        target_cash = expenses * target_months
        gap = max(0.0, target_cash - total_cash)

        status = "green" if months_covered >= target_months else "red"

        return {
            "total_cash": total_cash,
            "monthly_expenses": expenses,
            "months_covered": round(months_covered, 2),
            "target_months": target_months,
            "gap": round(gap, 2),
            "status": status,
        }

    def calculate_gbp(self, barclays_balance: float, chase_balance: float) -> dict:
        """Calculate GBP payment pipeline status.

        Returns dict with:
        - barclays_balance
        - barclays_minimum: from rules (default 300)
        - barclays_headroom: balance - minimum
        - chase_balance
        - chase_buffer_target: from rules (default 500)
        - can_top_up: True if Chase can cover Barclays shortfall
        - status: "green" if Barclays > minimum, else "red"
        """
        gbp_rules = self.rules.get("cushion", {}).get("gbp", {})
        barclays_min = gbp_rules.get("barclays_min", 300)
        chase_buffer = gbp_rules.get("chase_buffer", 500)

        barclays_headroom = barclays_balance - barclays_min
        can_top_up = chase_balance >= chase_buffer and barclays_headroom < 0

        status = "green" if barclays_balance >= barclays_min else "red"

        return {
            "barclays_balance": barclays_balance,
            "barclays_minimum": barclays_min,
            "barclays_headroom": round(barclays_headroom, 2),
            "chase_balance": chase_balance,
            "chase_buffer_target": chase_buffer,
            "can_top_up": can_top_up,
            "status": status,
        }
