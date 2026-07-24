class StressTest:
    def currency_shock(self, positions: list, shock_pct: float) -> dict:
        original_total = sum(p["cny_value"] for p in positions)
        by_position = []
        for p in positions:
            original = p["cny_value"]
            shocked = original * (1 + shock_pct / 100)
            impact = shocked - original
            by_position.append(
                {
                    "currency": p["currency"],
                    "amount": p["amount"],
                    "original_cny": original,
                    "shocked_cny": shocked,
                    "impact_cny": impact,
                }
            )
        shocked_total = original_total * (1 + shock_pct / 100)
        return {
            "original_total_cny": original_total,
            "shocked_total_cny": shocked_total,
            "impact_cny": shocked_total - original_total,
            "impact_pct": shock_pct,
            "by_position": by_position,
        }

    def void_period(
        self,
        monthly_rent: float,
        months: int,
        monthly_expenses: float = 0,
    ) -> dict:
        lost_rent = monthly_rent * months
        ongoing_costs = monthly_expenses * months
        return {
            "lost_rent": lost_rent,
            "ongoing_costs": ongoing_costs,
            "net_impact": lost_rent + ongoing_costs,
            "months_of_rent_lost": months,
        }
