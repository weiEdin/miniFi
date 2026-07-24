

from typing import Any


class TrendAnalyzer:
    def analyze(self, monthly_data: list[dict]) -> dict:
        """Analyze trends in net worth data.

        Args:
            monthly_data: list of dicts from NetWorthCurves.monthly_points()

        Returns dict with:
        - period: "YYYY-MM to YYYY-MM"
        - start_value: first month total_cny
        - end_value: last month total_cny
        - change_pct: percentage change
        - max_drawdown: largest peak-to-trough decline
        - milestones: list of significant events (e.g., crossed 1M CNY)
        """
        if not monthly_data:
            return {
                "period": "",
                "start_value": 0.0,
                "end_value": 0.0,
                "change_pct": 0.0,
                "max_drawdown": 0.0,
                "milestones": [],
            }

        start_date = monthly_data[0]["date"][:7]
        end_date = monthly_data[-1]["date"][:7]
        start_value = monthly_data[0]["total_cny"]
        end_value = monthly_data[-1]["total_cny"]

        if start_value != 0:
            change_pct = round((end_value - start_value) / abs(start_value) * 100, 2)
        else:
            change_pct = 0.0 if end_value == 0 else 100.0

        return {
            "period": f"{start_date} to {end_date}",
            "start_value": start_value,
            "end_value": end_value,
            "change_pct": change_pct,
            "max_drawdown": self._max_drawdown(monthly_data),
            "milestones": self._find_milestones(monthly_data),
        }

    def _max_drawdown(self, data: list[dict]) -> float:
        """Calculate maximum drawdown percentage."""
        if len(data) < 2:
            return 0.0

        peak = data[0]["total_cny"]
        max_dd = 0.0

        for point in data[1:]:
            value = point["total_cny"]
            if value > peak:
                peak = value
            if peak != 0:
                dd = (peak - value) / peak * 100
                if dd > max_dd:
                    max_dd = dd

        return round(max_dd, 2)

    def _find_milestones(self, data: list[dict]) -> list[dict]:
        """Find significant milestones (round numbers crossed)."""
        milestones: list[dict[str, Any]] = []
        thresholds = [500_000, 1_000_000, 2_000_000, 5_000_000, 10_000_000]

        if not data:
            return milestones

        prev_value = data[0]["total_cny"]

        for point in data:
            value = point["total_cny"]
            for threshold in thresholds:
                crossed_up = prev_value < threshold <= value
                crossed_down = prev_value >= threshold > value
                if crossed_up or crossed_down:
                    direction = "above" if crossed_up else "below"
                    milestones.append({
                        "date": point["date"],
                        "threshold": threshold,
                        "direction": direction,
                        "value": value,
                    })
            prev_value = value

        return milestones
