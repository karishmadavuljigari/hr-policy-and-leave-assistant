import pytest

from app.agent import agent_service


def test_unrelated_request_is_refused_without_running_tools(monkeypatch):
    def unexpected_call(*args, **kwargs):
        pytest.fail("No Gemini or leave tool should run for out-of-scope requests")

    monkeypatch.setattr(
        agent_service,
        "generate_with_budget",
        unexpected_call,
    )
    monkeypatch.setattr(
        agent_service,
        "get_leave_balance",
        unexpected_call,
    )
    monkeypatch.setattr(
        agent_service,
        "draft_leave_request",
        unexpected_call,
    )

    result = agent_service.execute_agent(
        "Tell me a joke about cricket.",
        {
            "employee_id": "EMP001",
            "role": "employee",
        },
    )

    assert result["message"] == (
        "I can only help with HR policies, "
        "leave balances, and leave requests."
    )
    assert result["citations"] == []
    assert result["found"] is None