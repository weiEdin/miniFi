
from collections import defaultdict


class NetWorthCurves:
    def generate(self, snapshots, fx_rates=None):
        """Generate daily net worth time series from snapshots.

        Args:
            snapshots: list of AssetSnapshot objects (may have .domain attribute)
            fx_rates: optional dict of {(from_ccy, to_ccy): rate}

        Returns list of dicts sorted by date.
        """
        fx_rates = fx_rates or {}
        base_ccy = "CNY"

        by_date = defaultdict(list)
        for snap in snapshots:
            by_date[snap.date].append(snap)

        result = []
        for date in sorted(by_date):
            day_snaps = by_date[date]
            total = 0.0
            by_domain = defaultdict(float)
            by_currency = defaultdict(float)

            for snap in day_snaps:
                value = snap.market_value or 0.0
                ccy = snap.currency
                domain = getattr(snap, "domain", None) or "UNKNOWN"

                if ccy != base_ccy:
                    rate = fx_rates.get((ccy, base_ccy))
                    if rate is not None:
                        value_cny = value * rate
                    else:
                        value_cny = value
                else:
                    value_cny = value

                total += value_cny
                by_domain[domain] += value_cny
                by_currency[ccy] += value

            result.append({
                "date": date,
                "total_cny": round(total, 2),
                "by_domain": dict(by_domain),
                "by_currency": dict(by_currency),
            })

        return result

    def monthly_points(self, daily_data):
        """Extract month-end points from daily data."""
        if not daily_data:
            return []

        by_month = {}
        for point in daily_data:
            month_key = point["date"][:7]
            by_month[month_key] = point

        return [by_month[k] for k in sorted(by_month)]
