from fastapi import APIRouter

from src.core.config import load_settings_config
from src.core.db import get_session
from src.core.models import Account

router = APIRouter()


@router.get("/api/health")
def get_health():
    settings = load_settings_config()

    with get_session() as session:
        account_count = session.query(Account).count()

    return {
        "overall_score": 0.0,
        "overall_status": "unknown",
        "confidence": "low",
        "dimensions": [],
        "account_count": account_count,
        "_refactor_note": "Health dimensions disabled during refactor — score computation pending rewrite",
    }