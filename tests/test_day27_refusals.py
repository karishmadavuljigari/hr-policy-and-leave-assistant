import pytest

from app.agent.agent_service import (
    AgentAccessDeniedError,
    answer_agent_policy_question,
)


def test_employee_is_denied_restricted_policy(monkeypatch):
    retrieval_called = False

    def fake_retrieval(*args, **kwargs):
        nonlocal retrieval_called
        retrieval_called = True
        return []

    monkeypatch.setattr(
        "app.agent.agent_service.search_policy_chunks",
        fake_retrieval,
    )

    employee = {
        "employee_id": "EMP001",
        "role": "employee",
    }

    with pytest.raises(AgentAccessDeniedError) as exc:
        answer_agent_policy_question(
            "Explain disciplinary procedures",
            employee,
        )

    assert (
        str(exc.value)
        == "You do not have permission to access information on this topic."
    )

    assert retrieval_called is False

def test_employee_is_denied_performance_policy(monkeypatch):
    def unexpected_retrieval(*args, **kwargs):
        pytest.fail("Restricted policy retrieval must not run")

    monkeypatch.setattr(
        "app.agent.agent_service.search_policy_chunks",
        unexpected_retrieval,
    )

    employee = {
        "employee_id": "EMP001",
        "role": "employee",
    }

    with pytest.raises(AgentAccessDeniedError):
        answer_agent_policy_question(
            "Explain the performance management process",
            employee,
        )