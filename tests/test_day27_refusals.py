import pytest

from app.agent.agent_service import (
    AgentAccessDeniedError,
    answer_agent_policy_question,
)


class FakeCursor:
    def __init__(self, topics):
        self.topics = topics

    def __enter__(self):
        return self

    def __exit__(self, exc_type, exc_value, traceback):
        pass

    def execute(self, query):
        pass

    def fetchall(self):
        return self.topics


class FakeConnection:
    def __init__(self, topics):
        self.topics = topics

    def cursor(self):
        return FakeCursor(self.topics)

    def close(self):
        pass


def install_fake_topics(monkeypatch, topics):
    monkeypatch.setattr(
        "app.services.policy_topic_service.get_database_connection",
        lambda: FakeConnection(topics),
    )


def test_employee_is_denied_restricted_policy(monkeypatch):
    install_fake_topics(
        monkeypatch,
        [
            (
                "disciplinary_procedures",
                "disciplinary procedures",
                ["disciplinary action"],
                "POL-012",
                "manager",
            )
        ],
    )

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
            "Explain disciplinary procedures",
            employee,
        )


def test_employee_is_denied_performance_policy(monkeypatch):
    install_fake_topics(
        monkeypatch,
        [
            (
                "performance_management",
                "performance management",
                ["performance review process"],
                "POL-011",
                "manager",
            )
        ],
    )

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
