from fastapi import APIRouter, HTTPException
from pydantic import BaseModel

from src.core.config import load_rules_config
from src.core.schemas import RulesConfig

router = APIRouter()

_config_cache: RulesConfig | None = None


def _get_config() -> RulesConfig:
    global _config_cache
    if _config_cache is None:
        _config_cache = load_rules_config()
    return _config_cache


class RuleUpdateRequest(BaseModel):
    value: float


def _get_rules_list():
    config = _get_config()
    rules = []
    for dimension_rules in config.dimensions.values():
        for rule in dimension_rules:
            rules.append(
                {
                    "rule_id": rule.rule_id,
                    "rule_type": rule.rule_type,
                    "value": rule.default_value,
                    "unit": rule.unit,
                    "scope": rule.scope,
                    "description": rule.description,
                }
            )
    return rules


@router.get("/api/rules")
def get_rules():
    rules = _get_rules_list()
    return {"rules": rules}


@router.put("/api/rules/{rule_id}")
def update_rule(rule_id: str, request: RuleUpdateRequest):
    config = _get_config()
    for dimension_rules in config.dimensions.values():
        for rule in dimension_rules:
            if rule.rule_id == rule_id:
                rule.default_value = request.value
                return {
                    "rule": {
                        "rule_id": rule.rule_id,
                        "rule_type": rule.rule_type,
                        "value": rule.default_value,
                        "unit": rule.unit,
                        "scope": rule.scope,
                        "description": rule.description,
                    }
                }
    raise HTTPException(status_code=404, detail=f"Rule {rule_id} not found")
