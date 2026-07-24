import pytest
from fastapi.testclient import TestClient
from src.api.app import create_app

client = TestClient(create_app())


def test_get_rule_types():
    response = client.get("/api/rule-types")
    assert response.status_code == 200
    data = response.json()
    assert "rule_types" in data
    assert len(data["rule_types"]) > 0


def test_create_rule_type():
    response = client.post(
        "/api/rule-types",
        json={
            "rule_id": "test_threshold",
            "rule_type": "threshold",
            "unit": "currency",
            "default_value": 100,
            "scope": "account",
            "description": "Test rule",
            "related_analyzer": "liquidity",
        },
    )
    assert response.status_code == 200
    data = response.json()
    assert data["rule_id"] == "test_threshold"
