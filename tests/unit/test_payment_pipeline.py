import pytest

from src.core.cushion.pipeline import PaymentPipelineMonitor


@pytest.fixture
def rules():
    return {
        "cushion": {
            "gbp": {"barclays_min": 300, "chase_buffer": 500},
        }
    }


def test_pipeline_healthy_balances(rules):
    monitor = PaymentPipelineMonitor(rules)
    accounts = [
        {"id": "barclays-1", "name": "Barclays Current"},
        {"id": "chase-1", "name": "Chase Current"},
    ]
    snapshots = [
        {"account_id": "barclays-1", "date": "2026-07-10", "balance": 800.0},
        {"account_id": "chase-1", "date": "2026-07-10", "balance": 1200.0},
    ]

    result = monitor.check_pipeline(accounts, snapshots)

    assert result["barclays"]["balance"] == 800.0
    assert result["barclays"]["minimum"] == 300
    assert result["barclays"]["headroom"] == 500.0
    assert result["barclays"]["status"] == "green"
    assert result["chase"]["balance"] == 1200.0
    assert result["chase"]["buffer_target"] == 500
    assert result["chase"]["can_top_up"] is False
    assert result["overall_status"] == "green"
    assert result["alerts"] == []


def test_pipeline_low_barclays_with_chase_topup(rules):
    monitor = PaymentPipelineMonitor(rules)
    accounts = [
        {"id": "barclays-1", "name": "Barclays Current"},
        {"id": "chase-1", "name": "Chase Current"},
    ]
    snapshots = [
        {"account_id": "barclays-1", "date": "2026-07-10", "balance": 150.0},
        {"account_id": "chase-1", "date": "2026-07-10", "balance": 800.0},
    ]

    result = monitor.check_pipeline(accounts, snapshots)

    assert result["barclays"]["balance"] == 150.0
    assert result["barclays"]["headroom"] == -150.0
    assert result["barclays"]["status"] == "yellow"
    assert result["chase"]["can_top_up"] is True
    assert result["overall_status"] == "yellow"
    assert len(result["alerts"]) == 2
    assert "below minimum" in result["alerts"][0]
    assert "can top up" in result["alerts"][1]


def test_pipeline_low_barclays_no_chase_support(rules):
    monitor = PaymentPipelineMonitor(rules)
    accounts = [
        {"id": "barclays-1", "name": "Barclays Current"},
        {"id": "chase-1", "name": "Chase Current"},
    ]
    snapshots = [
        {"account_id": "barclays-1", "date": "2026-07-10", "balance": 150.0},
        {"account_id": "chase-1", "date": "2026-07-10", "balance": 300.0},
    ]

    result = monitor.check_pipeline(accounts, snapshots)

    assert result["barclays"]["status"] == "red"
    assert result["chase"]["can_top_up"] is False
    assert result["overall_status"] == "red"
    assert "cannot top up" in result["alerts"][1]


def test_pipeline_missing_account(rules):
    monitor = PaymentPipelineMonitor(rules)
    accounts = [{"id": "barclays-1", "name": "Barclays Current"}]
    snapshots = []

    result = monitor.check_pipeline(accounts, snapshots)

    assert result["barclays"]["balance"] == 0.0
    assert result["chase"]["balance"] == 0.0
    assert result["overall_status"] == "red"
    assert len(result["alerts"]) == 2
