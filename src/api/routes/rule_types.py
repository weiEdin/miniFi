from fastapi import APIRouter

from src.core.config import load_rules_config
from src.core.write_layer import WriteLayer

router = APIRouter()


@router.get("/api/rule-types")
def get_rule_types():
    config = load_rules_config()
    rule_types = []
    for dimension_rules in config.dimensions.values():
        for rule in dimension_rules:
            rule_types.append(
                {
                    "rule_id": rule.rule_id,
                    "rule_type": rule.rule_type,
                    "unit": rule.unit,
                    "default_value": rule.default_value,
                    "scope": rule.scope,
                    "description": rule.description,
                    "related_analyzer": rule.related_analyzer,
                }
            )
    return {"rule_types": rule_types}


@router.post("/api/rule-types")
def create_rule_type(data: dict):
    rule_id = data.get("rule_id")
    if not rule_id:
        return {"error": "rule_id is required"}, 400

    WriteLayer.write_rule_type(rule_id, data)
    return {"rule_id": rule_id, "status": "created"}


@router.put("/api/rule-types/{rule_id}")
def update_rule_type(rule_id: str, data: dict):
    WriteLayer.write_rule_type(rule_id, data)
    return {"rule_id": rule_id, "status": "updated"}


@router.delete("/api/rule-types/{rule_id}")
def delete_rule_type(rule_id: str):
    success = WriteLayer.delete_rule_type(rule_id)
    if not success:
        return {"error": "Rule not found"}, 404
    return {"rule_id": rule_id, "status": "deleted"}
