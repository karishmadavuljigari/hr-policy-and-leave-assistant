
from decimal import Decimal
from types import SimpleNamespace
from unittest.mock import Mock

import pytest
from google.genai.errors import APIError

from app.services import llm_gateway as gateway


@pytest.fixture
def mock_gateway(monkeypatch):
    """Replace database and Gemini operations with safe mocks."""

    monkeypatch.setattr(
        gateway,
        "is_llm_kill_switch_enabled",
        lambda: False,
    )
    monkeypatch.setattr(
        gateway,
        "estimate_request_cost",
        lambda **kwargs: Decimal("0.01"),
    )
    monkeypatch.setattr(
        gateway,
        "reserve_llm_budget",
        Mock(side_effect=["primary-reservation", "fallback-reservation"]),
    )
    monkeypatch.setattr(gateway, "release_daily_budget", Mock())
    monkeypatch.setattr(
        gateway,
        "settle_daily_budget",
        Mock(return_value=True),
    )
    monkeypatch.setattr(gateway, "log_llm_usage", Mock())
    monkeypatch.setattr(
        gateway,
        "extract_token_usage",
        lambda response: {
            "input_tokens": 100,
            "output_tokens": 50,
            "thinking_tokens": 0,
            "cached_tokens": 0,
            "total_tokens": 150,
        },
    )
    monkeypatch.setattr(
        gateway,
        "calculate_gemini_cost",
        lambda **kwargs: Decimal("0.001"),
    )

    return monkeypatch


def make_response():
    """Create a fake Gemini response."""

    return SimpleNamespace(usage_metadata=object())


def test_primary_model_success(mock_gateway):
    generate = Mock(return_value=make_response())
    client = SimpleNamespace(
        models=SimpleNamespace(generate_content=generate)
    )

    mock_gateway.setattr(
        gateway,
        "get_gemini_client",
        lambda: client,
    )

    response = gateway.generate_with_budget(
        employee_id="EMP_TEST",
        model_name="gemini-3.5-flash-lite",
        prompt="Test question",
        config=SimpleNamespace(max_output_tokens=100),
    )

    assert response.usage_metadata is not None
    generate.assert_called_once()
    assert generate.call_args.kwargs["model"] == "gemini-3.5-flash-lite"
    gateway.settle_daily_budget.assert_called_once()
    gateway.log_llm_usage.assert_called_once()


def test_retryable_error_uses_fallback(mock_gateway):
    generate = Mock(
        side_effect=[
            APIError(503, {}),
            make_response(),
        ]
    )
    client = SimpleNamespace(
        models=SimpleNamespace(generate_content=generate)
    )

    mock_gateway.setattr(
        gateway,
        "get_gemini_client",
        lambda: client,
    )
    mock_gateway.setattr(
        gateway,
        "get_fallback_model",
        lambda: "gemini-3.1-flash-lite",
    )

    response = gateway.generate_with_budget(
        employee_id="EMP_TEST",
        model_name="gemini-3.5-flash-lite",
        prompt="Test question",
        config=SimpleNamespace(max_output_tokens=100),
    )

    assert response.usage_metadata is not None
    assert generate.call_count == 2
    assert generate.call_args_list[0].kwargs["model"] == (
        "gemini-3.5-flash-lite"
    )
    assert generate.call_args_list[1].kwargs["model"] == (
        "gemini-3.1-flash-lite"
    )
    gateway.release_daily_budget.assert_called_once_with(
        "primary-reservation"
    )
    gateway.settle_daily_budget.assert_called_once_with(
        reservation_id="fallback-reservation",
        actual_cost_usd=Decimal("0.001"),
    )
    gateway.log_llm_usage.assert_called_once()
    assert gateway.log_llm_usage.call_args.kwargs["model_name"] == (
        "gemini-3.1-flash-lite"
    )


def test_non_retryable_error_does_not_use_fallback(mock_gateway):
    generate = Mock(side_effect=APIError(401, {}))
    client = SimpleNamespace(
        models=SimpleNamespace(generate_content=generate)
    )

    mock_gateway.setattr(
        gateway,
        "get_gemini_client",
        lambda: client,
    )
    mock_gateway.setattr(
        gateway,
        "get_fallback_model",
        lambda: "gemini-3.1-flash-lite",
    )

    with pytest.raises(APIError):
        gateway.generate_with_budget(
            employee_id="EMP_TEST",
            model_name="gemini-3.5-flash-lite",
            prompt="Test question",
            config=SimpleNamespace(max_output_tokens=100),
        )

    generate.assert_called_once()
    gateway.release_daily_budget.assert_called_once_with(
        "primary-reservation"
    )
    gateway.settle_daily_budget.assert_not_called()
    gateway.log_llm_usage.assert_not_called()


def test_budget_exhaustion_blocks_generation(mock_gateway):
    reserve = Mock(return_value=None)
    generate = Mock()

    mock_gateway.setattr(
        gateway,
        "reserve_llm_budget",
        reserve,
    )

    mock_gateway.setattr(
        gateway,
        "get_gemini_client",
        lambda: SimpleNamespace(
            models=SimpleNamespace(generate_content=generate)
        ),
    )

    with pytest.raises(gateway.LLMBudgetExceededError):
        gateway.generate_with_budget(
            employee_id="EMP_TEST",
            model_name="gemini-3.5-flash-lite",
            prompt="Test question",
            config=SimpleNamespace(max_output_tokens=100),
        )

    reserve.assert_called_once()
    generate.assert_not_called()

def test_fallback_budget_exhaustion_blocks_fallback(mock_gateway):
    reserve = Mock(
        side_effect=["primary-reservation", None]
    )
    generate = Mock(side_effect=APIError(503, {}))

    client = SimpleNamespace(
        models=SimpleNamespace(generate_content=generate)
    )

    mock_gateway.setattr(
        gateway,
        "reserve_llm_budget",
        reserve,
    )
    mock_gateway.setattr(
        gateway,
        "get_gemini_client",
        lambda: client,
    )
    mock_gateway.setattr(
        gateway,
        "get_fallback_model",
        lambda: "gemini-3.1-flash-lite",
    )

    with pytest.raises(
        gateway.LLMBudgetExceededError,
        match="fallback was not attempted",
    ):
        gateway.generate_with_budget(
            employee_id="EMP_TEST",
            model_name="gemini-3.5-flash-lite",
            prompt="Test question",
            config=SimpleNamespace(max_output_tokens=100),
        )

    assert reserve.call_count == 2
    generate.assert_called_once()
    gateway.release_daily_budget.assert_called_once_with(
        "primary-reservation"
    )
    gateway.settle_daily_budget.assert_not_called()

def test_cached_tokens_receive_discount():
    usage = {
        "input_tokens": 1000,
        "cached_tokens": 400,
        "output_tokens": 100,
        "thinking_tokens": 20,
        "total_tokens": 1120,
    }

    cost = gateway.calculate_gemini_cost(
        usage=usage,
        model_name="gemini-3.5-flash-lite",
    )

    assert cost == Decimal("0.000492")


def test_cached_tokens_cannot_exceed_input_tokens():
    usage = {
        "input_tokens": 100,
        "cached_tokens": 150,
        "output_tokens": 20,
        "thinking_tokens": 0,
        "total_tokens": 120,
    }

    with pytest.raises(ValueError, match="Cached tokens"):
        gateway.calculate_gemini_cost(
            usage=usage,
            model_name="gemini-3.5-flash-lite",
        )

def test_kill_switch_blocks_generation(mock_gateway):
    """Do not reserve budget or call Gemini when kill switch is enabled."""

    mock_gateway.setattr(
        gateway,
        "is_llm_kill_switch_enabled",
        lambda: True,
    )

    with pytest.raises(
        RuntimeError,
        match="disabled by the kill switch",
    ):
        gateway.generate_with_budget(
            employee_id="EMP001",
            model_name="gemini-3.5-flash-lite",
            prompt="Test prompt",
            config=SimpleNamespace(max_output_tokens=100),
        )

    gateway.reserve_llm_budget.assert_not_called()