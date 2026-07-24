from fastapi import APIRouter, HTTPException
from pydantic import BaseModel

from src.core.config import load_accounts_config
from src.core.write_layer import WriteLayer

router = APIRouter()


class RuleInstanceRequest(BaseModel):
    account_id: str
    rule_id: str
    value: float


class RuleInstanceUpdateRequest(BaseModel):
    value: float


@router.get("/api/rule-instances")
def get_rule_instances(account_id: str | None = None):
    config = load_accounts_config()
    rule_instances = []

    # refactored: accounts is now dict[str, AccountConfig]; AccountConfig no longer
    # carries a `rules` field — return empty list (old per-account rules feature removed).
    for acc_id, account in config.accounts.items():
        if account_id and acc_id != account_id:
            continue
        rules = getattr(account, "rules", None)
        if not rules:
            continue
        alerts = getattr(rules, "alerts", None)
        if alerts is not None:
            if alerts.balance_below is not None:
                rule_instances.append(
                    {
                        "id": f"{acc_id}_balance_below",
                        "account_id": acc_id,
                        "rule_id": "balance_below",
                        "value": alerts.balance_below,
                    }
                )
            if alerts.balance_critical is not None:
                rule_instances.append(
                    {
                        "id": f"{acc_id}_balance_critical",
                        "account_id": acc_id,
                        "rule_id": "balance_critical",
                        "value": alerts.balance_critical,
                    }
                )
            if getattr(alerts, "buffer_months", None) is not None:
                rule_instances.append(
                    {
                        "id": f"{acc_id}_buffer_months",
                        "account_id": acc_id,
                        "rule_id": "buffer_months",
                        "value": alerts.buffer_months,
                    }
                )
        if getattr(rules, "staleness_days", None) is not None:
            rule_instances.append(
                {
                    "id": f"{acc_id}_staleness_days",
                    "account_id": acc_id,
                    "rule_id": "staleness_days",
                    "value": rules.staleness_days,
                }
            )

    return {"rule_instances": rule_instances}


@router.post("/api/rule-instances")
def create_rule_instance(data: RuleInstanceRequest):
    instance_id = WriteLayer.write_rule_instance(
        data.account_id, data.rule_id, data.value
    )
    return {"id": instance_id, "status": "created"}


@router.put("/api/rule-instances/{instance_id}")
def update_rule_instance(instance_id: str, data: RuleInstanceUpdateRequest):
    parts = instance_id.rsplit("_", 1)
    if len(parts) != 2:
        raise HTTPException(status_code=400, detail="Invalid instance_id format")

    account_id, rule_id = parts
    WriteLayer.write_rule_instance(account_id, rule_id, data.value)
    return {"id": instance_id, "status": "updated"}


@router.delete("/api/rule-instances/{instance_id}")
def delete_rule_instance(instance_id: str):
    parts = instance_id.rsplit("_", 1)
    if len(parts) != 2:
        raise HTTPException(status_code=400, detail="Invalid instance_id format")

    account_id, rule_id = parts
    WriteLayer.delete_rule_instance(account_id, rule_id)
    return {"id": instance_id, "status": "deleted"}
