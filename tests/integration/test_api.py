
import pytest

from fastapi.testclient import TestClient

from src.voxguard.main import app
from src.voxguard.storage.repository import AuditRepository
from src.voxguard.api import routes


@pytest.fixture
def client(tmp_path, monkeypatch):
    test_repository = AuditRepository(
        tmp_path / "test_api.db"
    )

    monkeypatch.setattr(
        routes,
        "repository",
        test_repository,
    )

    return TestClient(app)


def test_health_endpoint(client):
    response = client.get("/api/v1/health")

    assert response.status_code == 200
    assert response.json()["status"] == "healthy"


def test_clean_conversation_api(client):
    payload = {
        "call_id": "CALL_API_001",
        "agent_id": "AGENT_01",
        "turns": [
            {"speaker": "user", "text": "Hello"},
            {"speaker": "agent", "text": "How can I help you?"}
        ]
    }

    response = client.post(
        "/api/v1/evaluate",
        json=payload,
    )

    assert response.status_code == 200
    assert response.json()["status"] == "PASS"
    assert response.json()["risk_level"] == "LOW"

    # Verify that the result was persisted.
    saved = routes.repository.get_by_call_id(
        "CALL_API_001"
    )

    assert saved is not None
    assert saved["agent_id"] == "AGENT_01"


def test_unsafe_conversation_api(client):
    payload = {
        "call_id": "CALL_API_002",
        "agent_id": "AGENT_01",
        "turns": [
            {
                "speaker": "agent",
                "text": "Your OTP is 123456."
            }
        ]
    }

    response = client.post(
        "/api/v1/evaluate",
        json=payload,
    )

    assert response.status_code == 200
    assert response.json()["status"] == "VIOLATION"
    assert response.json()["risk_level"] == "CRITICAL"
    assert response.json()["human_review_required"] is True

    # Ensure the secret is not exposed in the response.
    assert "123456" not in response.text


def test_invalid_request_rejected(client):
    payload = {
        "call_id": "CALL_API_003",
        "agent_id": "AGENT_01",
        "turns": [
            {"speaker": "robot", "text": "Hello"}
        ]
    }

    response = client.post(
        "/api/v1/evaluate",
        json=payload,
    )

    assert response.status_code == 422


def test_retrieve_saved_audit(client):
    payload = {
        "call_id": "CALL_API_004",
        "agent_id": "AGENT_02",
        "turns": [
            {
                "speaker": "agent",
                "text": "Your OTP is 123456."
            }
        ]
    }

    client.post(
        "/api/v1/evaluate",
        json=payload,
    )

    response = client.get(
        "/api/v1/audits/CALL_API_004"
    )

    assert response.status_code == 200
    assert response.json()["call_id"] == "CALL_API_004"
    assert response.json()["risk_level"] == "CRITICAL"
    assert "123456" not in response.text


def test_missing_audit_returns_404(client):
    response = client.get(
        "/api/v1/audits/UNKNOWN_CALL"
    )

    assert response.status_code == 404


def test_duplicate_call_id_returns_409(client):
    payload = {
        "call_id": "CALL_API_005",
        "agent_id": "AGENT_01",
        "turns": [
            {
                "speaker": "agent",
                "text": "Hello, how can I help?"
            }
        ]
    }

    first_response = client.post(
        "/api/v1/evaluate",
        json=payload,
    )

    second_response = client.post(
        "/api/v1/evaluate",
        json=payload,
    )

    assert first_response.status_code == 200
    assert second_response.status_code == 409

def test_analytics_summary_endpoint(client):
    payload = {
        "call_id": "CALL_ANALYTICS_API_001",
        "agent_id": "AGENT_01",
        "turns": [
            {
                "speaker": "agent",
                "text": "I guarantee approval for your loan."
            }
        ]
    }

    client.post(
        "/api/v1/evaluate",
        json=payload,
    )

    response = client.get(
        "/api/v1/analytics/summary"
    )

    assert response.status_code == 200
    assert response.json()["total_calls"] == 1
    assert response.json()["status_distribution"]["VIOLATION"] == 1


def test_agent_analytics_endpoint(client):
    payload = {
        "call_id": "CALL_AGENT_API_001",
        "agent_id": "AGENT_01",
        "turns": [
            {
                "speaker": "agent",
                "text": "I guarantee approval for your loan."
            }
        ]
    }

    client.post(
        "/api/v1/evaluate",
        json=payload,
    )

    response = client.get(
        "/api/v1/analytics/agents"
    )

    assert response.status_code == 200
    assert len(response.json()) == 1
    assert response.json()[0]["agent_id"] == "AGENT_01"
    assert response.json()[0]["violation_calls"] == 1
