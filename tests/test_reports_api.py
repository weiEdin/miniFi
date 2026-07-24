from fastapi.testclient import TestClient

from src.api.app import create_app


def test_reports_returns_200():
    app = create_app()
    client = TestClient(app)
    response = client.get("/api/reports")
    assert response.status_code == 200


def test_reports_response_structure():
    app = create_app()
    client = TestClient(app)
    response = client.get("/api/reports")
    data = response.json()
    assert "reports" in data
    assert isinstance(data["reports"], list)


def test_reports_contains_weekly_check():
    app = create_app()
    client = TestClient(app)
    response = client.get("/api/reports")
    reports = response.json()["reports"]
    ids = [r["id"] for r in reports]
    assert "weekly_check" in ids


def test_reports_contains_monthly_cfo():
    app = create_app()
    client = TestClient(app)
    response = client.get("/api/reports")
    reports = response.json()["reports"]
    ids = [r["id"] for r in reports]
    assert "monthly_cfo" in ids


def test_reports_have_required_fields():
    app = create_app()
    client = TestClient(app)
    response = client.get("/api/reports")
    reports = response.json()["reports"]
    for report in reports:
        assert "id" in report
        assert "name" in report
        assert "last_generated" in report
        assert "status" in report
