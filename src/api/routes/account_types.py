from fastapi import APIRouter

from src.core.config import load_account_types_config

router = APIRouter()


@router.get("/api/account-types")
def get_account_types():
    config = load_account_types_config()
    return config.model_dump()