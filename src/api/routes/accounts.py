import uuid
from datetime import datetime

from fastapi import APIRouter, HTTPException

from src.core.db import get_session
from src.core.models import Account, Position, SynchronizerConfig, FxRate
from src.api.routes.positions import _current_value, _position_to_dict

router = APIRouter()


def _get_fx_rate(session, from_currency: str, to_currency: str) -> float:
    """Get exchange rate from from_currency to to_currency.
    
    Uses latest available rate. Returns 1.0 if currencies are the same
    or if no rate is found.
    """
    if from_currency == to_currency:
        return 1.0
    
    # Try direct rate first
    rate = session.query(FxRate).filter(
        FxRate.from_currency == from_currency,
        FxRate.to_currency == to_currency,
    ).order_by(FxRate.date.desc()).first()
    
    if rate:
        return rate.rate
    
    # Try inverse rate
    inverse = session.query(FxRate).filter(
        FxRate.from_currency == to_currency,
        FxRate.to_currency == from_currency,
    ).order_by(FxRate.date.desc()).first()
    
    if inverse and inverse.rate != 0:
        return 1.0 / inverse.rate
    
    # Try cross rate via common base (CNY, EUR, USD, GBP)
    for base in ["CNY", "EUR", "USD", "GBP"]:
        from_base = session.query(FxRate).filter(
            FxRate.from_currency == base,
            FxRate.to_currency == from_currency,
        ).order_by(FxRate.date.desc()).first()
        
        to_base = session.query(FxRate).filter(
            FxRate.from_currency == base,
            FxRate.to_currency == to_currency,
        ).order_by(FxRate.date.desc()).first()
        
        if from_base and to_base and from_base.rate != 0:
            return to_base.rate / from_base.rate
    
    # Fallback: return 1.0 (no conversion)
    return 1.0


def _calculate_balance_with_fx(session, account_currency: str, positions: list) -> float:
    """Calculate total balance converting all positions to account currency."""
    total = 0.0
    for p in positions:
        value = _current_value(session, p.id)
        if value is None:
            continue
        
        # Convert to account currency if needed
        if p.currency and p.currency != account_currency:
            rate = _get_fx_rate(session, p.currency, account_currency)
            total += value * rate
        else:
            total += value
    
    return total


@router.get("/api/accounts")
def get_accounts():
    with get_session() as session:
        accounts = session.query(Account).all()
        result = []
        for a in accounts:
            positions = session.query(Position).filter(Position.account_id == a.id).all()
            balance = _calculate_balance_with_fx(session, a.currency, positions)
            config = session.query(SynchronizerConfig).filter(
                SynchronizerConfig.account_id == a.id
            ).first()
            result.append(_account_to_dict(a, balance=balance, synchronizer_id=config.id if config else None))
        return {"accounts": result}


@router.get("/api/accounts/{account_id}")
def get_account(account_id: str):
    with get_session() as session:
        account = session.query(Account).filter(Account.id == account_id).first()
        if not account:
            raise HTTPException(status_code=404, detail="Account not found")
        positions = session.query(Position).filter(Position.account_id == account_id).all()
        balance = _calculate_balance_with_fx(session, account.currency, positions)
        config = session.query(SynchronizerConfig).filter(
            SynchronizerConfig.account_id == account_id
        ).first()
        return _account_to_dict(account, balance=balance, synchronizer_id=config.id if config else None)


@router.get("/api/accounts/{account_id}/positions")
def get_account_positions(account_id: str):
    with get_session() as session:
        account = session.query(Account).filter(Account.id == account_id).first()
        if not account:
            raise HTTPException(status_code=404, detail="Account not found")
        positions = session.query(Position).filter(Position.account_id == account_id).all()
        return {"positions": [_position_to_dict(session, p) for p in positions]}


@router.post("/api/accounts")
def create_account(data: dict):
    with get_session() as session:
        account_id = data.get("id") or f"acc_{uuid.uuid4().hex[:12]}"
        account = Account(
            id=account_id,
            name=data["name"],
            institution=data.get("institution", ""),
            country=data.get("country", ""),
            account_type=data["account_type"],
            currency=data.get("currency", "GBP"),
            detail=data.get("detail", ""),
            owner=data.get("owner", "wei"),
            is_active=data.get("is_active", True),
            account_number=data.get("account_number", ""),
            sort_code=data.get("sort_code", ""),
            created_at=datetime.now().isoformat(),
        )
        session.add(account)
        session.commit()
        return {"status": "created", "account_id": account_id}


def _check_account_readonly(account):
    if not account.is_active:
        raise HTTPException(status_code=403, detail="Account is deactivated (read-only)")


@router.put("/api/accounts/{account_id}")
def update_account(account_id: str, data: dict):
    with get_session() as session:
        account = session.query(Account).filter(Account.id == account_id).first()
        if not account:
            raise HTTPException(status_code=404, detail="Account not found")
        _check_account_readonly(account)
        editable_fields = ["name", "institution", "country", "account_type", "currency", "detail", "owner", "account_number", "sort_code"]
        for field in editable_fields:
            if field in data:
                setattr(account, field, data[field])
        account.updated_at = datetime.now().isoformat()
        session.commit()
        return {"status": "updated", "account_id": account_id}


@router.put("/api/accounts/{account_id}/deactivate")
def deactivate_account(account_id: str):
    with get_session() as session:
        account = session.query(Account).filter(Account.id == account_id).first()
        if not account:
            raise HTTPException(status_code=404, detail="Account not found")
        account.is_active = False
        account.updated_at = datetime.now().isoformat()
        session.commit()
        return {"status": "deactivated", "account_id": account_id}


@router.put("/api/accounts/{account_id}/activate")
def activate_account(account_id: str):
    with get_session() as session:
        account = session.query(Account).filter(Account.id == account_id).first()
        if not account:
            raise HTTPException(status_code=404, detail="Account not found")
        account.is_active = True
        account.updated_at = datetime.now().isoformat()
        session.commit()
        return {"status": "activated", "account_id": account_id}


@router.delete("/api/accounts/{account_id}")
def delete_account(account_id: str):
    with get_session() as session:
        account = session.query(Account).filter(Account.id == account_id).first()
        if not account:
            raise HTTPException(status_code=404, detail="Account not found")
        
        if account.is_active:
            raise HTTPException(status_code=403, detail="Cannot delete an active account. Please deactivate it first.")
        
        from src.core.models import SynchronizerConfig
        configs = session.query(SynchronizerConfig).filter(
            SynchronizerConfig.account_id == account_id
        ).all()
        
        for config in configs:
            config.account_id = None
            config.account_name = None
        
        session.delete(account)
        session.commit()
        return {"status": "deleted", "account_id": account_id}


def _account_to_dict(account: Account, balance: float = 0, synchronizer_id: str = None) -> dict:
    return {
        "id": account.id,
        "name": account.name,
        "institution": account.institution,
        "country": account.country,
        "account_type": account.account_type,
        "currency": account.currency,
        "detail": account.detail or "",
        "owner": account.owner,
        "is_active": account.is_active,
        "account_number": account.account_number or "",
        "sort_code": account.sort_code or "",
        "balance": balance,
        "synchronizer_id": synchronizer_id,
        "created_at": account.created_at,
        "updated_at": account.updated_at,
    }
