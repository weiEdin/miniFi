from fastapi import APIRouter

from src.core.config import load_commodities_config

router = APIRouter()


@router.get("/api/commodity-types")
def get_commodity_types():
    config = load_commodities_config()
    return config.model_dump()