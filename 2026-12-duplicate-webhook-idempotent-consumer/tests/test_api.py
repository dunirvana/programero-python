import pytest
from fastapi.testclient import TestClient

from app.main import app


@pytest.fixture
def client(tmp_path, monkeypatch):
    monkeypatch.setenv("DATABASE_PATH", str(tmp_path / "api.db"))
    with TestClient(app) as test_client:
        test_client.put("/accounts/acc-1")
        yield test_client


def test_duplicate_webhook_credits_only_once(client):
    payload = {"event_id": "evt-1", "account_id": "acc-1", "amount_cents": 5_000}

    first = client.post("/webhooks/payments", json=payload)
    second = client.post("/webhooks/payments", json=payload)

    assert first.json() == {"status": "processed"}
    assert second.json() == {"status": "duplicate"}
    assert client.get("/accounts/acc-1").json()["balance_cents"] == 5_000


def test_unknown_account_returns_404_and_can_be_retried(client):
    payload = {"event_id": "evt-9", "account_id": "acc-9", "amount_cents": 1_000}

    assert client.post("/webhooks/payments", json=payload).status_code == 404

    client.put("/accounts/acc-9")
    assert client.post("/webhooks/payments", json=payload).json() == {"status": "processed"}
