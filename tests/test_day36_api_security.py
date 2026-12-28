import pytest
from fastapi import FastAPI
from fastapi.testclient import TestClient

from app.api import agent_routes, policy_routes
from app.api.dependencies import get_current_user
from app.staff_access.service import StaffAccessDeniedError


@pytest.fixture
def client():
    test_app = FastAPI()
    test_app.include_router(agent_routes.router)
    test_app.include_router(policy_routes.router)

    test_app.dependency_overrides[get_current_user] = lambda: {
        "employee_id": "TEST001",
        "full_name": "Test User",
        "role": "employee",
    }

    return TestClient(test_app)


def deny_access(_staff):
    raise StaffAccessDeniedError(
        "Staff eligibility cannot currently be verified."
    )


def unexpected_call(*args, **kwargs):
    pytest.fail("Downstream processing must not run.")


def test_agent_denies_unverified_staff(client, monkeypatch):
    monkeypatch.setattr(
        agent_routes, "validate_staff_eligibility", deny_access
    )
    monkeypatch.setattr(
        agent_routes, "execute_agent", unexpected_call
    )

    response = client.post(
        "/agent/chat",
        json={"message": "What is the leave policy?"},
    )

    assert response.status_code == 403


def test_policy_endpoint_denies_unverified_staff(client, monkeypatch):
    monkeypatch.setattr(
        policy_routes, "validate_staff_eligibility", deny_access
    )
    monkeypatch.setattr(
        policy_routes, "search_policy_chunks", unexpected_call
    )

    response = client.post(
        "/policies/ask",
        json={"question": "What is the leave policy?"},
    )

    assert response.status_code == 403

def allow_access(_staff):
    return object()


def test_agent_blocks_sensitive_message_before_processing(
    client, monkeypatch
):
    monkeypatch.setattr(
        agent_routes, "validate_staff_eligibility", allow_access
    )
    monkeypatch.setattr(
        agent_routes, "execute_agent", unexpected_call
    )

    response = client.post(
        "/agent/chat",
        json={"message": "Customer email is customer@example.com"},
    )

    assert response.status_code == 400
    assert "customer@example.com" not in response.text


def test_policy_blocks_sensitive_message_before_processing(
    client, monkeypatch
):
    monkeypatch.setattr(
        policy_routes, "validate_staff_eligibility", allow_access
    )
    monkeypatch.setattr(
        policy_routes, "search_policy_chunks", unexpected_call
    )

    response = client.post(
        "/policies/ask",
        json={"question": "Customer email is customer@example.com"},
    )

    assert response.status_code == 400
    assert "customer@example.com" not in response.text