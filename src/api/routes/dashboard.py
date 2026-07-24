from fastapi import APIRouter

from src.core.config import load_settings_config
from src.core.db import get_session
from src.core.models import Account, Position
from src.api.routes.positions import _current_value
from src.api.routes.accounts import _get_fx_rate

router = APIRouter()


@router.get("/api/dashboard")
def get_dashboard():
    settings = load_settings_config()
    base_currency = settings.base_currency

    with get_session() as session:
        accounts = (
            session.query(Account).filter(Account.is_active == True).all()  # noqa: E712
        )
        account_ids = [a.id for a in accounts]

        positions = (
            session.query(Position).filter(Position.account_id.in_(account_ids)).all()
            if account_ids else []
        )

        net_worth = 0.0
        cash_balance = 0.0
        total_assets = 0.0
        total_liabilities = 0.0
        asset_count = 0
        liability_count = 0
        
        # Group by currency
        assets_by_currency = {}
        liabilities_by_currency = {}

        for p in positions:
            value = _current_value(session, p.id)
            if value is None:
                continue
            
            # Convert to base currency if needed
            if p.currency and p.currency != base_currency:
                rate = _get_fx_rate(session, p.currency, base_currency)
                converted_value = value * rate
            else:
                converted_value = value
            
            # Get original currency value
            currency = p.currency or base_currency
            
            if p.type == "liability":
                net_worth += converted_value  # value already negative for liability
                total_liabilities += abs(converted_value)
                liability_count += 1
                
                # Group by original currency
                if currency not in liabilities_by_currency:
                    liabilities_by_currency[currency] = {"original": 0.0, "converted": 0.0}
                liabilities_by_currency[currency]["original"] += abs(value)
                liabilities_by_currency[currency]["converted"] += abs(converted_value)
            else:
                net_worth += converted_value
                total_assets += converted_value
                asset_count += 1
                
                # Group by original currency
                if currency not in assets_by_currency:
                    assets_by_currency[currency] = {"original": 0.0, "converted": 0.0}
                assets_by_currency[currency]["original"] += value
                assets_by_currency[currency]["converted"] += converted_value

            if p.asset_type == "cash":
                cash_balance += converted_value

        account_count = len(accounts)
        position_count = len(positions)

    return {
        "net_worth": net_worth,
        "net_worth_currency": base_currency,
        "cash_balance": cash_balance,
        "total_assets": total_assets,
        "total_liabilities": total_liabilities,
        "account_count": account_count,
        "position_count": position_count,
        "asset_count": asset_count,
        "liability_count": liability_count,
        "assets_by_currency": assets_by_currency,
        "liabilities_by_currency": liabilities_by_currency,
        "health_score": 0.0,
        "health_status": "unknown",
    }