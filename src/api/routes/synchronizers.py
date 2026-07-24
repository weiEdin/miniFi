import json
import uuid
from datetime import datetime

from fastapi import APIRouter, HTTPException

from src.core.db import get_session
from src.core.models import Account, Position, SynchronizerConfig, SyncHistory
from src.plugins.synchronizers.ibkr import IbkrSynchronizer

router = APIRouter()

SYNCHRONIZERS = {
    "ibkr": IbkrSynchronizer,
}


def _get_synchronizer(provider: str):
    if provider not in SYNCHRONIZERS:
        raise HTTPException(status_code=400, detail=f"Unknown provider: {provider}")
    return SYNCHRONIZERS[provider]()


def _config_to_dict(config: SynchronizerConfig) -> dict:
    return {
        "id": config.id,
        "name": config.name,
        "provider": config.provider,
        "token": config.token,
        "query_id": config.query_id,
        "url": config.url,
        "account_id": config.account_id,
        "account_name": config.account_name,
        "is_active": config.is_active,
        "last_sync_at": config.last_sync_at,
        "last_sync_status": config.last_sync_status,
        "last_sync_error": config.last_sync_error,
        "cached_reference_code": config.cached_reference_code,
        "cached_reference_code_expires_at": config.cached_reference_code_expires_at,
        "created_at": config.created_at,
        "updated_at": config.updated_at,
    }


def _build_preview(config_id: str, parsed: dict) -> dict:
    with get_session() as session:
        account = session.query(Account).filter(
            Account.account_number == parsed["account_id"]
        ).first()

        existing_account = account is not None
        account_name = f"IBKR {parsed['account_name']}" if not existing_account else account.name

        existing_positions = []
        if account:
            existing_positions = [
                p.name for p in session.query(Position).filter(
                    Position.account_id == account.id
                ).all()
            ]

        all_items = parsed["positions"] + parsed["cash"]
        will_create = []
        will_update = []
        will_delete = []

        for item in all_items:
            if item["name"] in existing_positions:
                will_update.append({
                    "name": item["name"],
                    "value": item["value"],
                    "currency": item["currency"],
                })
            else:
                will_create.append({
                    "name": item["name"],
                    "value": item["value"],
                    "currency": item["currency"],
                })

        for pos_name in existing_positions:
            if pos_name not in [item["name"] for item in all_items]:
                will_delete.append({"name": pos_name})

        return {
            "account_id": parsed["account_id"],
            "account_name": parsed["account_name"],
            "account_exists": existing_account,
            "account_action": "update" if existing_account else "create",
            "date": parsed["date"],
            "positions": all_items,
            "will_create_account": not existing_account,
            "will_create_positions": will_create,
            "will_update_positions": will_update,
            "will_delete_positions": will_delete,
        }


@router.get("/api/synchronizers")
def list_synchronizers():
    with get_session() as session:
        configs = session.query(SynchronizerConfig).all()
        return {"synchronizers": [_config_to_dict(c) for c in configs]}


@router.get("/api/synchronizers/{config_id}")
def get_synchronizer(config_id: str):
    with get_session() as session:
        config = session.query(SynchronizerConfig).filter(
            SynchronizerConfig.id == config_id
        ).first()
        if not config:
            raise HTTPException(status_code=404, detail="Synchronizer not found")
        return _config_to_dict(config)


@router.post("/api/synchronizers")
def create_synchronizer(data: dict):
    with get_session() as session:
        config_id = data.get("id") or f"sync_{uuid.uuid4().hex[:12]}"

        existing = session.query(SynchronizerConfig).filter(
            SynchronizerConfig.id == config_id
        ).first()
        if existing:
            raise HTTPException(status_code=409, detail="Synchronizer already exists")

        config = SynchronizerConfig(
            id=config_id,
            name=data["name"],
            provider=data["provider"],
            token=data["token"],
            query_id=data["query_id"],
            url=data["url"],
            account_id=data.get("account_id"),
            is_active=data.get("is_active", True),
            created_at=datetime.now().isoformat(),
        )
        session.add(config)
        session.commit()

        return {"status": "created", "id": config_id}


@router.put("/api/synchronizers/{config_id}")
def update_synchronizer(config_id: str, data: dict):
    with get_session() as session:
        config = session.query(SynchronizerConfig).filter(
            SynchronizerConfig.id == config_id
        ).first()
        if not config:
            raise HTTPException(status_code=404, detail="Synchronizer not found")

        editable_fields = ["name", "provider", "token", "query_id", "url", "account_id", "account_name", "is_active", "cached_reference_code", "cached_reference_code_expires_at"]
        for field in editable_fields:
            if field in data:
                setattr(config, field, data[field])

        config.updated_at = datetime.now().isoformat()
        session.commit()

        return {"status": "updated", "id": config_id}


@router.delete("/api/synchronizers/{config_id}")
def delete_synchronizer(config_id: str):
    with get_session() as session:
        config = session.query(SynchronizerConfig).filter(
            SynchronizerConfig.id == config_id
        ).first()
        if not config:
            raise HTTPException(status_code=404, detail="Synchronizer not found")

        session.delete(config)
        session.commit()

        return {"status": "deleted", "id": config_id}


@router.get("/api/synchronizers/{config_id}/history")
def get_sync_history(config_id: str):
    with get_session() as session:
        config = session.query(SynchronizerConfig).filter(
            SynchronizerConfig.id == config_id
        ).first()
        if not config:
            raise HTTPException(status_code=404, detail="Synchronizer not found")

        histories = session.query(SyncHistory).filter(
            SyncHistory.synchronizer_id == config_id
        ).order_by(SyncHistory.synced_at.desc()).limit(5).all()

        return {
            "history": [
                {
                    "id": h.id,
                    "synced_at": h.synced_at,
                    "account_id": h.account_id,
                    "account_name": h.account_name,
                    "positions_count": h.positions_count,
                    "created_count": h.created_count,
                    "updated_count": h.updated_count,
                    "deleted_count": h.deleted_count,
                    "positions_summary": json.loads(h.positions_summary) if h.positions_summary else [],
                }
                for h in histories
            ]
        }


@router.post("/api/synchronizers/{config_id}/sync")
def sync_synchronizer(config_id: str, confirm: bool = False):
    with get_session() as session:
        config = session.query(SynchronizerConfig).filter(
            SynchronizerConfig.id == config_id
        ).first()
        if not config:
            raise HTTPException(status_code=404, detail="Synchronizer not found")

        if not config.is_active:
            raise HTTPException(status_code=400, detail="Synchronizer is disabled")

        if config.account_id:
            account = session.query(Account).filter(Account.id == config.account_id).first()
            if account and not account.is_active:
                raise HTTPException(
                    status_code=400, 
                    detail=f"Account '{account.name}' is deactivated. Please activate it first before syncing."
                )

        synchronizer = _get_synchronizer(config.provider)

        if not confirm:
            try:
                ref_code = synchronizer._get_reference_code(config)
                xml_content = synchronizer._get_statement(ref_code, config)
                parsed = synchronizer._parse_xml(xml_content)
                preview = _build_preview(config_id, parsed)
                return {"status": "preview", "preview": preview}
            except Exception as e:
                raise HTTPException(status_code=500, detail=str(e))

        result = synchronizer.sync(config)
        session.commit()

        if not result.errors:
            parsed = synchronizer._parse_xml(
                synchronizer._get_statement(
                    synchronizer._get_reference_code(config),
                    config
                )
            )
            
            positions_summary = [
                {"name": p["name"], "value": p["value"], "currency": p["currency"]}
                for p in parsed.get("positions", []) + parsed.get("cash", [])
            ]

            history = SyncHistory(
                id=f"synch_{uuid.uuid4().hex[:12]}",
                synchronizer_id=config_id,
                synced_at=datetime.now().isoformat(),
                account_id=config.account_id,
                account_name=parsed.get("account_name"),
                positions_count=len(parsed.get("positions", [])) + len(parsed.get("cash", [])),
                created_count=result.created,
                updated_count=result.updated,
                deleted_count=result.deleted,
                positions_summary=json.dumps(positions_summary),
            )
            session.add(history)

            all_history = session.query(SyncHistory).filter(
                SyncHistory.synchronizer_id == config_id
            ).order_by(SyncHistory.synced_at.desc()).all()

            if len(all_history) > 5:
                for h in all_history[5:]:
                    session.delete(h)

            session.commit()

        return {
            "status": "completed",
            "created": result.created,
            "updated": result.updated,
            "deleted": result.deleted,
            "errors": result.errors,
        }
