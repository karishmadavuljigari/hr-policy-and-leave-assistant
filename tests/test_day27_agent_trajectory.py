from types import SimpleNamespace

from app.agent import agent_service


def test_agent_calls_leave_balance_in_expected_sequence(monkeypatch):
    events = []

    function_call = SimpleNamespace(
        name="get_leave_balance",
        args={},
    )

    first_response = SimpleNamespace(
        candidates=[
            SimpleNamespace(
                content=SimpleNamespace(
                    parts=[
                        SimpleNamespace(function_call=function_call)
                    ]
                )
            )
        ],
        text=None,
    )

    second_response = SimpleNamespace(
        candidates=[
            SimpleNamespace(
                content=SimpleNamespace(parts=[])
            )
        ],
        text="Your earned leave balance is 16 days.",
    )

    class FakeModels:
        def __init__(self):
            self.responses = [first_response, second_response]

        def generate_content(self, **kwargs):
            events.append("gemini")
            return self.responses.pop(0)

    fake_client = SimpleNamespace(models=FakeModels())

    def fake_balance(employee_id):
        events.append("get_leave_balance")
        assert employee_id == "EMP001"
        return {"earned_leave": {"available": 16}}

    monkeypatch.setattr(
        agent_service,
        "get_gemini_client",
        lambda: fake_client,
    )
    monkeypatch.setattr(
        agent_service,
        "get_generation_model",
        lambda: "test-model",
    )
    monkeypatch.setattr(
        agent_service,
        "get_leave_balance",
        fake_balance,
    )

    result = agent_service.execute_agent(
        "What is my leave balance?",
        {
            "employee_id": "EMP001",
            "role": "employee",
        },
    )

    assert events == [
        "gemini",
        "get_leave_balance",
        "gemini",
    ]
    assert result["message"] == "Your earned leave balance is 16 days."

def test_agent_stops_after_two_iterations(monkeypatch):
    events = []

    function_call = SimpleNamespace(
        name="get_leave_balance",
        args={},
    )

    repeated_response = SimpleNamespace(
        candidates=[
            SimpleNamespace(
                content=SimpleNamespace(
                    parts=[
                        SimpleNamespace(function_call=function_call)
                    ]
                )
            )
        ],
        text=None,
    )

    class FakeModels:
        def __init__(self):
            self.calls = 0

        def generate_content(self, **kwargs):
            self.calls += 1
            events.append("gemini")
            return repeated_response

    fake_models = FakeModels()
    fake_client = SimpleNamespace(models=fake_models)

    def fake_balance(employee_id):
        events.append("get_leave_balance")
        return {"earned_leave": {"available": 16}}

    monkeypatch.setattr(
        agent_service,
        "get_gemini_client",
        lambda: fake_client,
    )
    monkeypatch.setattr(
        agent_service,
        "get_generation_model",
        lambda: "test-model",
    )
    monkeypatch.setattr(
        agent_service,
        "get_leave_balance",
        fake_balance,
    )

    result = agent_service.execute_agent(
        "What is my leave balance?",
        {
            "employee_id": "EMP001",
            "role": "employee",
        },
    )

    assert fake_models.calls == 2
    assert events == [
        "gemini",
        "get_leave_balance",
        "gemini",
        "get_leave_balance",
    ]
    assert result["message"] == (
        "I could not complete that request. Please try again."
    )