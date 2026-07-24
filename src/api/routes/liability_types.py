from fastapi import APIRouter

from src.core.config import load_liability_types_config

router = APIRouter()


@router.get("/api/liability-types")
def get_liability_types():
    config = load_liability_types_config()
    return config.model_dump()
