import pytest
from fastapi.testclient import TestClient
from src.api.app import create_app

client = TestClient(create_app())


def test_get_rule_instances():
    response = client.get("/api/rule-instances")
    assert response.status_code == 200
    data = response.json()
    assert "rule_instances" in data


def test_get_rule_instances_by_account():
    response = client.get("/api/rule-instances?account_id=acct_barclays")
    assert response.status_code == 200
    data = response.json()
    assert "rule_instances" in data


def test_create_rule_instance():
    response = client.post(
        "/api/rule-instances",
        json={"account_id": "acct_barclays", "rule_id": "balance_below", "value": 400},
    )
    assert response.status_code == 200
    data = response.json()
    assert data["status"] == "created"


def test_create_rule_instance_missing_fields():
    response = client.post("/api/rule-instances", json={"account_id": "acct_barclays"})
    assert response.status_code == 422


def test_delete_rule_instance():
    response = client.delete("/api/rule-instances/acct_barclays_balance_below")
    assert response.status_code == 200
    data = response.json()
    assert data["status"] == "deleted"


def test_update_rule_instance():
    # First create an instance
    client.post(
        "/api/rule-instances",
        json={"account_id": "acct_barclays", "rule_id": "balance_below", "value": 400},
    )
    # Then update it
    response = client.put(
        "/api/rule-instances/acct_barclays_balance_below",
        json={"value": 500},
    )
    assert response.status_code == 200
    data = response.json()
    assert data["status"] == "updated"
