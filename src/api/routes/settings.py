from pathlib import Path

import yaml
from fastapi import APIRouter

from src.core.config import load_settings_config
from src.core.schemas import SettingsConfig

router = APIRouter()

CONFIG_DIR = Path(__file__).parent.parent.parent.parent / "config"


@router.get("/api/settings")
def get_settings():
    config = load_settings_config()
    return config.model_dump()


@router.put("/api/settings")
def update_settings(data: SettingsConfig):
    config_path = CONFIG_DIR / "settings.yaml"
    with open(config_path, "w") as f:
        yaml.dump(data.model_dump(), f, default_flow_style=False, allow_unicode=True)
    return data.model_dump()
