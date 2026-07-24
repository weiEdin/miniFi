from fastapi import APIRouter

from src.core.config import load_asset_types_config

router = APIRouter()


@router.get("/api/asset-types")
def get_asset_types():
    config = load_asset_types_config()
    return config.model_dump()