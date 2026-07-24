import uuid
from datetime import datetime

from fastapi import APIRouter, HTTPException
from sqlalchemy import func

from src.core.db import get_session
from src.core.models import Position, PositionHistory, Account

router = APIRouter()


def _check_account_readonly(session, account_id):
    account = session.query(Account).filter(Account.id == account_id).first()
    if account and not account.is_active:
        raise HTTPException(status_code=403, detail="Account is deactivated (read-only)")


def _normalize_value(position_type, value):
    """Liability values are stored as negative numbers."""
    if position_type == "liability" and value is not None and value > 0:
        return -value
    return value


def _current_value(session, position_id) -> float:
    """Latest history value for a position (by date desc, then created_at desc)."""
    latest = (
        session.query(PositionHistory)
        .filter(PositionHistory.position_id == position_id)
        .order_by(PositionHistory.date.desc(), PositionHistory.created_at.desc())
        .first()
    )
    return latest.value if latest else 0.0


def _latest_history_subquery(session):
    """Subquery returning the latest PositionHistory id per position_id.

    Uses a window function over (date desc, created_at desc).
    """
    from sqlalchemy import literal_column, over

    rn = over(
        func.row_number(),
        partition_by=PositionHistory.position_id,
        order_by=(PositionHistory.date.desc(), PositionHistory.created_at.desc()),
    ).label("rn")
    subq = (
        session.query(PositionHistory.id, PositionHistory.position_id, PositionHistory.value, rn)
        .subquery()
    )
    return subq


@router.get("/api/positions")
def get_positions(account_id: str = None):
    with get_session() as session:
        query = session.query(Position)
        if account_id:
            query = query.filter(Position.account_id == account_id)
        else:
            query = query.join(Account).filter(Account.is_active == True)
        positions = query.all()
        return {"positions": [_position_to_dict(session, p) for p in positions]}


@router.get("/api/positions/{position_id}")
def get_position(position_id: str):
    with get_session() as session:
        position = session.query(Position).filter(Position.id == position_id).first()
        if not position:
            raise HTTPException(status_code=404, detail="Position not found")
        return _position_to_dict(session, position)


@router.post("/api/positions")
def create_position(data: dict):
    with get_session() as session:
        _check_account_readonly(session, data["account_id"])
        position_id = data.get("id") or f"pos_{uuid.uuid4().hex[:12]}"
        position = Position(
            id=position_id,
            account_id=data["account_id"],
            name=data["name"],
            type=data["type"],
            asset_type=data.get("asset_type"),
            liability_type=data.get("liability_type"),
            currency=data.get("currency", "GBP"),
            memo=data.get("memo", ""),
            interest_rate=data.get("interest_rate"),
            created_at=datetime.now().isoformat(),
        )
        session.add(position)

        raw_value = data.get("value", 0)
        value = _normalize_value(data["type"], float(raw_value) if raw_value is not None else 0.0)

        today = datetime.now().strftime("%Y-%m-%d")
        history = PositionHistory(
            id=f"posh_{uuid.uuid4().hex[:12]}",
            position_id=position_id,
            value=value,
            date=today,
        )
        session.add(history)

        session.commit()
        return {"status": "created", "position_id": position_id}


@router.put("/api/positions/{position_id}")
def update_position(position_id: str, data: dict):
    with get_session() as session:
        position = session.query(Position).filter(Position.id == position_id).first()
        if not position:
            raise HTTPException(status_code=404, detail="Position not found")
        _check_account_readonly(session, position.account_id)

        editable_fields = ["name", "type", "asset_type", "liability_type", "currency", "memo", "interest_rate"]
        for field in editable_fields:
            if field in data:
                setattr(position, field, data[field])

        if "value" in data:
            raw_value = data["value"]
            value = _normalize_value(position.type, float(raw_value) if raw_value is not None else 0.0)
            today = datetime.now().strftime("%Y-%m-%d")
            existing = (
                session.query(PositionHistory)
                .filter(PositionHistory.position_id == position_id, PositionHistory.date == today)
                .first()
            )
            if existing:
                existing.value = value
            else:
                history = PositionHistory(
                    id=f"posh_{uuid.uuid4().hex[:12]}",
                    position_id=position_id,
                    value=value,
                    date=today,
                )
                session.add(history)

        position.updated_at = datetime.now().isoformat()
        session.commit()
        return {"status": "updated", "position_id": position_id}


@router.delete("/api/positions/{position_id}")
def delete_position(position_id: str):
    with get_session() as session:
        position = session.query(Position).filter(Position.id == position_id).first()
        if not position:
            raise HTTPException(status_code=404, detail="Position not found")
        _check_account_readonly(session, position.account_id)
        session.delete(position)
        session.commit()
        return {"status": "deleted", "position_id": position_id}


@router.get("/api/positions/{position_id}/history")
def get_position_history(position_id: str, days: int = 30):
    with get_session() as session:
        position = session.query(Position).filter(Position.id == position_id).first()
        if not position:
            raise HTTPException(status_code=404, detail="Position not found")
        history = (
            session.query(PositionHistory)
            .filter(PositionHistory.position_id == position_id)
            .order_by(PositionHistory.date.desc(), PositionHistory.created_at.desc())
            .limit(days)
            .all()
        )
        return {"history": [{"value": h.value, "date": h.date} for h in history]}


@router.post("/api/positions/{position_id}/history")
def add_position_history(position_id: str, data: dict):
    with get_session() as session:
        position = session.query(Position).filter(Position.id == position_id).first()
        if not position:
            raise HTTPException(status_code=404, detail="Position not found")
        _check_account_readonly(session, position.account_id)

        date_str = data.get("date", "")
        raw_value = data.get("value")

        if not date_str or raw_value is None:
            raise HTTPException(status_code=400, detail="date and value are required")

        try:
            datetime.strptime(date_str, "%Y-%m-%d")
        except ValueError:
            raise HTTPException(status_code=400, detail="date must be in YYYY-MM-DD format")

        value = _normalize_value(position.type, float(raw_value))

        existing = (
            session.query(PositionHistory)
            .filter(PositionHistory.position_id == position_id, PositionHistory.date == date_str)
            .first()
        )
        if existing:
            existing.value = value
        else:
            entry = PositionHistory(
                id=f"posh_{uuid.uuid4().hex[:12]}",
                position_id=position_id,
                value=value,
                date=date_str,
            )
            session.add(entry)

        session.commit()
        return {"status": "ok", "date": date_str, "value": value}


@router.delete("/api/positions/{position_id}/history/{date}")
def delete_position_history(position_id: str, date: str):
    with get_session() as session:
        position = session.query(Position).filter(Position.id == position_id).first()
        if not position:
            raise HTTPException(status_code=404, detail="Position not found")
        _check_account_readonly(session, position.account_id)

        entry = (
            session.query(PositionHistory)
            .filter(PositionHistory.position_id == position_id, PositionHistory.date == date)
            .first()
        )
        if not entry:
            raise HTTPException(status_code=404, detail="History entry not found")

        session.delete(entry)
        session.commit()
        return {"status": "deleted", "date": date}


def _position_to_dict(session, position: Position) -> dict:
    return {
        "id": position.id,
        "account_id": position.account_id,
        "name": position.name,
        "type": position.type,
        "asset_type": position.asset_type,
        "liability_type": position.liability_type,
        "value": _current_value(session, position.id),
        "currency": position.currency,
        "memo": position.memo or "",
        "interest_rate": position.interest_rate,
        "created_at": position.created_at,
        "updated_at": position.updated_at,
    }