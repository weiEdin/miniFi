from datetime import datetime, timedelta
from typing import Optional

import requests

from src.core.db import get_session
from src.core.models import FxRate


class FxRateFetcher:
    BASE_URL = "https://api.frankfurter.dev/v2"

    def fetch_rates_v2(self, date: str, base: str = "EUR", quotes: Optional[list[str]] = None) -> dict[str, float]:
        """Fetch rates using v2 API with base currency and optional quotes filter."""
        params = {"date": date, "base": base}
        if quotes:
            params["quotes"] = ",".join(quotes)
        
        response = requests.get(f"{self.BASE_URL}/rates", params=params)
        response.raise_for_status()
        
        data = response.json()
        rates = {}
        for item in data:
            if item["base"] == base and item["quote"] != base:
                rates[item["quote"]] = item["rate"]
        return rates

    def fetch_rates(self, date: str, base: str = "EUR") -> dict[str, float]:
        """Legacy method for backward compatibility."""
        return self.fetch_rates_v2(date, base)

    def get_rate(self, date: str, from_ccy: str, to_ccy: str) -> float | None:
        with get_session() as session:
            rate = session.query(FxRate).filter_by(
                date=date,
                from_currency=from_ccy,
                to_currency=to_ccy,
            ).first()

            if rate:
                return rate.rate

            check_date = datetime.strptime(date, "%Y-%m-%d")
            for _ in range(5):
                check_date -= timedelta(days=1)
                rate = session.query(FxRate).filter_by(
                    date=check_date.strftime("%Y-%m-%d"),
                    from_currency=from_ccy,
                    to_currency=to_ccy,
                ).first()

                if rate:
                    return rate.rate

            return None

    def sync_today(self, base_currency: str = "CNY", currencies: list[str] | None = None) -> dict:
        """Sync today's rates for the given currencies using the specified base.

        Only stores rates for the specified base currency. Other cross rates
        are calculated on-the-fly by the API. When ``currencies`` is None,
        defaults to the standard six-currency list.
        """
        if currencies is None:
            currencies = ["CNY", "USD", "GBP", "EUR", "JPY", "HKD"]
        today = datetime.now().strftime("%Y-%m-%d")
        other_currencies = [c for c in currencies if c != base_currency]

        rates = self.fetch_rates_v2(today, base_currency, quotes=other_currencies)
        
        count = 0
        with get_session() as session:
            # Delete existing rates for this date to ensure only one base currency per day
            session.query(FxRate).filter(FxRate.date == today).delete()
            
            # Add new rates for the specified base currency
            for currency, rate in rates.items():
                session.add(
                    FxRate(
                        id=f"{today}_{base_currency}_{currency}",
                        date=today,
                        from_currency=base_currency,
                        to_currency=currency,
                        rate=rate,
                    )
                )
                count += 1
        
        return {
            "synced_at": today,
            "base_currency": base_currency,
            "rates_count": count,
        }

    def update_cache(self, start_date: str, end_date: str) -> int:
        count = 0
        current_date = datetime.strptime(start_date, "%Y-%m-%d")
        end = datetime.strptime(end_date, "%Y-%m-%d")

        while current_date <= end:
            date_str = current_date.strftime("%Y-%m-%d")
            try:
                rates = self.fetch_rates(date_str)
                with get_session() as session:
                    for currency, rate in rates.items():
                        existing = session.query(FxRate).filter_by(
                            date=date_str,
                            from_currency="EUR",
                            to_currency=currency,
                        ).first()

                        if not existing:
                            session.add(
                                FxRate(
                                    id=f"{date_str}_{currency}",
                                    date=date_str,
                                    from_currency="EUR",
                                    to_currency=currency,
                                    rate=rate,
                                )
                            )
                            count += 1
            except Exception:
                pass

            current_date += timedelta(days=1)

        return count
