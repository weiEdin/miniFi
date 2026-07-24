class YieldCalculator:
    @staticmethod
    def gross_yield(annual_rent: float, property_value: float) -> float:
        if property_value <= 0:
            return 0.0
        return (annual_rent / property_value) * 100

    @staticmethod
    def net_yield(annual_rent: float, annual_expenses: float, property_value: float) -> float:
        if property_value <= 0:
            return 0.0
        return ((annual_rent - annual_expenses) / property_value) * 100

    @staticmethod
    def cash_on_cash_return(annual_net_cashflow: float, total_cash_invested: float) -> float:
        if total_cash_invested <= 0:
            return 0.0
        return (annual_net_cashflow / total_cash_invested) * 100

    @staticmethod
    def ltv(mortgage_balance: float, property_value: float) -> float:
        if property_value <= 0:
            return 0.0
        return (mortgage_balance / property_value) * 100

    @staticmethod
    def interest_coverage(annual_rent: float, annual_mortgage_interest: float) -> float:
        if annual_mortgage_interest <= 0:
            return 0.0
        return annual_rent / annual_mortgage_interest
