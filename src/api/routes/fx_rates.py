from fastapi import APIRouter, HTTPException

from src.core.config import load_settings_config
from src.core.fx.fetcher import FxRateFetcher
from src.core.models import FxRate
from src.core.db import get_session

router = APIRouter()


@router.post("/api/fx-rates/sync")
def sync_fx_rates(base_currency: str | None = None):
    """Sync today's exchange rates for the configured supported currencies.

    Base currency defaults to settings.base_currency. If a base_currency
    query param is supplied it must be in settings.supported_currencies
    (else 400).
    """
    settings = load_settings_config()
    base = base_currency or settings.base_currency
    if base not in settings.supported_currencies:
        raise HTTPException(
            status_code=400,
            detail=f"base_currency {base!r} not in supported_currencies",
        )
    fetcher = FxRateFetcher()
    try:
        return fetcher.sync_today(base_currency=base, currencies=settings.supported_currencies)
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Failed to sync rates: {str(e)}")


@router.get("/api/fx-rates")
def list_fx_rates(date: str = None):
    """List exchange rates, optionally filtered by date."""
    with get_session() as session:
        query = session.query(FxRate)
        if date:
            query = query.filter(FxRate.date == date)
        rates = query.order_by(FxRate.date.desc(), FxRate.from_currency, FxRate.to_currency).limit(100).all()
        
        return [
            {
                "id": rate.id,
                "date": rate.date,
                "from_currency": rate.from_currency,
                "to_currency": rate.to_currency,
                "rate": rate.rate,
            }
            for rate in rates
        ]


@router.get("/api/fx-rates/latest")
def get_latest_rates():
    """Get the latest rates for all base currencies (calculated from synced data)."""
    with get_session() as session:
        # Find the most recent date with rates
        latest_date = session.query(FxRate.date).order_by(FxRate.date.desc()).first()
        
        if not latest_date:
            return {"date": None, "rates": {}}
        
        rates = session.query(FxRate).filter(
            FxRate.date == latest_date[0],
        ).all()
        
        # Build lookup: rates[from][to] = rate
        rate_lookup = {}
        for rate in rates:
            if rate.from_currency not in rate_lookup:
                rate_lookup[rate.from_currency] = {}
            rate_lookup[rate.from_currency][rate.to_currency] = rate.rate
        
        # Get all currencies that have rates
        all_currencies = set()
        for rate in rates:
            all_currencies.add(rate.from_currency)
            all_currencies.add(rate.to_currency)
        
        # Find a common base currency that has rates to all others
        # Prefer CNY, then EUR, then any currency with most rates
        common_base = None
        for preferred in ["CNY", "EUR", "USD", "GBP"]:
            if preferred in rate_lookup and len(rate_lookup[preferred]) >= len(all_currencies) - 1:
                common_base = preferred
                break
        
        if not common_base:
            # Find currency with most outgoing rates
            max_rates = 0
            for currency in rate_lookup:
                if len(rate_lookup[currency]) > max_rates:
                    max_rates = len(rate_lookup[currency])
                    common_base = currency
        
        if not common_base:
            return {"date": latest_date[0], "rates": {}}
        
        # Calculate cross rates using common base
        # Formula: base -> quote = (common_base -> quote) / (common_base -> base)
        rates_by_base = {}
        for base in all_currencies:
            rates_by_base[base] = {}
            for quote in all_currencies:
                if base == quote:
                    continue
                
                # Direct rate exists
                if base in rate_lookup and quote in rate_lookup[base]:
                    rates_by_base[base][quote] = rate_lookup[base][quote]
                # Calculate via common base
                elif common_base in rate_lookup:
                    common_to_quote = rate_lookup[common_base].get(quote)
                    common_to_base = rate_lookup[common_base].get(base)
                    
                    if common_to_quote is not None and common_to_base is not None and common_to_base != 0:
                        rates_by_base[base][quote] = common_to_quote / common_to_base
        
        return {
            "date": latest_date[0],
            "rates": rates_by_base,
        }
