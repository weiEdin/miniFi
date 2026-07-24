from unittest.mock import patch

import pytest
import yaml
from fastapi.testclient import TestClient

from src.api.app import app
from src.core.db import init_db, reset_db


@pytest.fixture
def client():
    return TestClient(app)


@pytest.fixture(autouse=True)
def temp_settings(tmp_path, monkeypatch):
    cfg = tmp_path / "settings.yaml"
    cfg.write_text(yaml.safe_dump({
        "base_currency": "CNY",
        "supported_currencies": ["CNY", "USD", "GBP"],
        "fx_provider": "frankfurter",
        "health_score": {"weights": {}, "status_weights": {}},
        "transfer_matching": {"enabled": True, "rules": []},
    }))
    monkeypatch.setattr("src.api.routes.fx_rates.load_settings_config", lambda: __import__("src.core.config", fromlist=["load_settings_config"]).load_settings_config(tmp_path / "settings.yaml"))
    init_db(":memory:")
    yield
    reset_db()


def test_sync_uses_supported_currencies(client):
    with patch("src.api.routes.fx_rates.FxRateFetcher") as Fetcher:
        inst = Fetcher.return_value
        inst.sync_today.return_value = {"synced_at": "2026-07-22", "base_currency": "CNY", "rates_count": 2}
        resp = client.post("/api/fx-rates/sync")
    assert resp.status_code == 200
    inst.sync_today.assert_called_once_with(base_currency="CNY", currencies=["CNY", "USD", "GBP"])


def test_sync_rejects_base_not_in_supported(client):
    with patch("src.api.routes.fx_rates.FxRateFetcher"):
        resp = client.post("/api/fx-rates/sync?base_currency=SGD")
    assert resp.status_code == 400