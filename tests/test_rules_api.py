from fastapi.testclient import TestClient

from src.api.app import create_app


def test_rules_returns_200():
    app = create_app()
    client = TestClient(app)
    response = client.get("/api/rules")
    assert response.status_code == 200


def test_rules_response_structure():
    app = create_app()
    client = TestClient(app)
    response = client.get("/api/rules")
    data = response.json()
    assert "rules" in data
    assert isinstance(data["rules"], list)


def test_rules_have_required_fields():
    app = create_app()
    client = TestClient(app)
    response = client.get("/api/rules")
    rules = response.json()["rules"]
    for rule in rules:
        assert "rule_id" in rule
        assert "rule_type" in rule
        assert "value" in rule
        assert "unit" in rule
        assert "scope" in rule
        assert "description" in rule


def test_rules_contains_known_rules():
    app = create_app()
    client = TestClient(app)
    response = client.get("/api/rules")
    rules = response.json()["rules"]
    rule_ids = [r["rule_id"] for r in rules]
    assert "green_months" in rule_ids
    assert "alerts.balance_below" in rule_ids
    assert "staleness_days" in rule_ids


def test_rules_from_dimensions_section():
    app = create_app()
    client = TestClient(app)
    response = client.get("/api/rules")
    rules = response.json()["rules"]
    green_months = next(r for r in rules if r["rule_id"] == "green_months")
    assert green_months["rule_type"] == "threshold"
    assert green_months["unit"] == "months"
    assert green_months["scope"] == "global"


def test_update_rule_returns_200():
    app = create_app()
    client = TestClient(app)
    response = client.put("/api/rules/green_months", json={"value": 8})
    assert response.status_code == 200


def test_update_rule_returns_updated_rule():
    app = create_app()
    client = TestClient(app)
    response = client.put("/api/rules/green_months", json={"value": 8})
    data = response.json()
    assert "rule" in data
    rule = data["rule"]
    assert rule["rule_id"] == "green_months"
    assert rule["value"] == 8


def test_update_rule_preserves_other_fields():
    app = create_app()
    client = TestClient(app)
    response = client.put("/api/rules/green_months", json={"value": 8})
    rule = response.json()["rule"]
    assert rule["rule_type"] == "threshold"
    assert rule["unit"] == "months"
    assert rule["scope"] == "global"


def test_update_nonexistent_rule_returns_404():
    app = create_app()
    client = TestClient(app)
    response = client.put("/api/rules/nonexistent_rule", json={"value": 1})
    assert response.status_code == 404


def test_update_rule_value_persists_in_config():
    app = create_app()
    client = TestClient(app)
    client.put("/api/rules/yellow_months", json={"value": 4})
    response = client.get("/api/rules")
    rules = response.json()["rules"]
    yellow_months = next(r for r in rules if r["rule_id"] == "yellow_months")
    assert yellow_months["value"] == 4


def test_rules_excludes_transfer_matching():
    app = create_app()
    client = TestClient(app)
    response = client.get("/api/rules")
    rules = response.json()["rules"]
    rule_ids = [r["rule_id"] for r in rules]
    assert "same_owner_same_currency" not in rule_ids
