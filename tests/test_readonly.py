import pytest
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker
from sqlalchemy.pool import StaticPool

from src.core.models import Base, Account
from src.core import db as db_module


@pytest.fixture(autouse=True)
def setup_db():
    engine = create_engine(
        "sqlite:///:memory:",
        connect_args={"check_same_thread": False},
        poolclass=StaticPool,
    )
    Base.metadata.create_all(engine)
    TestSession = sessionmaker(bind=engine)

    db_module._engine = engine
    db_module._SessionLocal = TestSession

    yield

    db_module._engine = None
    db_module._SessionLocal = None


def _create_account(is_active: bool) -> str:
    account_id = f"acc_test_{'active' if is_active else 'deactivated'}"
    with db_module.get_session() as session:
        account = Account(
            id=account_id,
            name="Test Account",
            institution="Test",
            account_type="current",
            is_active=is_active,
        )
        session.add(account)
    return account_id


def _make_client():
    from fastapi.testclient import TestClient
    from src.api.app import create_app
    return TestClient(create_app())


def test_deactivated_account_update_fails():
    account_id = _create_account(is_active=False)
    client = _make_client()
    response = client.put(
        f"/api/accounts/{account_id}",
        json={"name": "New Name"},
    )
    assert response.status_code == 403
    assert "read-only" in response.json()["detail"].lower()


def test_deactivated_account_delete_fails():
    account_id = _create_account(is_active=False)
    client = _make_client()
    response = client.delete(f"/api/accounts/{account_id}")
    assert response.status_code == 403


def test_deactivated_account_position_create_fails():
    account_id = _create_account(is_active=False)
    client = _make_client()
    response = client.post(
        "/api/positions",
        json={
            "account_id": account_id,
            "name": "Test Position",
            "type": "asset",
        },
    )
    assert response.status_code == 403


def test_active_account_allows_mutations():
    account_id = _create_account(is_active=True)
    client = _make_client()
    response = client.put(
        f"/api/accounts/{account_id}",
        json={"name": "Updated Name"},
    )
    assert response.status_code == 200


def test_activate_account_works():
    account_id = _create_account(is_active=False)
    client = _make_client()
    response = client.put(f"/api/accounts/{account_id}/activate")
    assert response.status_code == 200

    # Now should allow edits
    response = client.put(
        f"/api/accounts/{account_id}",
        json={"name": "Updated Name"},
    )
    assert response.status_code == 200
