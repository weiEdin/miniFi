from collections import defaultdict


class PropertyPnL:
    @staticmethod
    def generate(
        property_id: str,
        year: int,
        valuations: list,
        transactions: list,
    ) -> dict:
        """Generate annual P&L for a property.

        Returns dict with:
        - property_id, year
        - total_income (sum of income transactions)
        - total_expenses (sum of expense transactions)
        - net_income (income - expenses)
        - expense_breakdown (dict of category -> amount)
        - start_value, end_value (from valuations)
        - value_change (end - start)
        """
        year_str = str(year)

        year_transactions = [
            t for t in transactions if t.date.startswith(year_str)
        ]

        total_income = 0.0
        total_expenses = 0.0
        expense_breakdown: dict[str, float] = defaultdict(float)

        for t in year_transactions:
            if t.tx_type == "income":
                total_income += t.amount
            elif t.tx_type == "expense":
                total_expenses += t.amount
                expense_breakdown[t.category] += t.amount

        year_valuations = sorted(
            [v for v in valuations if v.date.startswith(year_str)],
            key=lambda v: v.date,
        )

        start_value = year_valuations[0].estimated_value if year_valuations else 0.0
        end_value = year_valuations[-1].estimated_value if year_valuations else 0.0

        return {
            "property_id": property_id,
            "year": year,
            "total_income": total_income,
            "total_expenses": total_expenses,
            "net_income": total_income - total_expenses,
            "expense_breakdown": dict(expense_breakdown),
            "start_value": start_value,
            "end_value": end_value,
            "value_change": end_value - start_value,
        }
