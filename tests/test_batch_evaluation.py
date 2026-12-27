from unittest.mock import Mock

import pytest

from app.services import batch_evaluation_service as batch_service
from app.services.batch_evaluation_service import (
    prepare_evaluation_requests,
)


def test_prepare_multiple_evaluation_requests():
    requests = prepare_evaluation_requests(
        ["What is casual leave?", "How do I apply for earned leave?"]
    )

    assert len(requests) == 2


def test_empty_question_list_is_rejected():
    with pytest.raises(ValueError, match="At least one"):
        prepare_evaluation_requests([])


def test_blank_question_is_rejected():
    with pytest.raises(ValueError, match="cannot be empty"):
        prepare_evaluation_requests(["What is casual leave?", "   "])


def test_single_question_is_supported():
    requests = prepare_evaluation_requests(["What is sick leave?"])

    assert len(requests) == 1

def test_batch_submission_blocked_by_kill_switch(monkeypatch):
    monkeypatch.setenv("LLM_KILL_SWITCH", "true")

    client = Mock()
    monkeypatch.setattr(
        batch_service,
        "get_gemini_client",
        lambda: client,
    )

    with pytest.raises(RuntimeError, match="kill switch"):
        batch_service.submit_evaluation_batch(
            employee_id="EMP001",
            questions=["What is casual leave?"],
        )

    client.batches.create.assert_not_called()

def test_batch_budget_exhaustion_blocks_submission(monkeypatch):
    monkeypatch.setattr(
        batch_service,
        "estimate_request_cost",
        lambda **kwargs: 0.50,
    )

    monkeypatch.setattr(
        batch_service,
        "reserve_llm_budget",
        lambda **kwargs: None,
    )

    client = Mock()
    monkeypatch.setattr(
        batch_service,
        "get_gemini_client",
        lambda: client,
    )

    with pytest.raises(
        batch_service.LLMBudgetExceededError,
        match="Insufficient daily budget",
    ):
        batch_service.submit_evaluation_batch(
            employee_id="EMP001",
            questions=["What is casual leave?"],
        )

    client.batches.create.assert_not_called()

def test_failed_gemini_submission_releases_reservation(monkeypatch):
    reservation_id = "test-reservation-123"

    monkeypatch.setattr(
        batch_service,
        "estimate_request_cost",
        lambda **kwargs: 0.01,
    )

    monkeypatch.setattr(
        batch_service,
        "reserve_llm_budget",
        lambda **kwargs: reservation_id,
    )

    release_mock = Mock()
    monkeypatch.setattr(
        batch_service,
        "release_daily_budget",
        release_mock,
    )

    client = Mock()
    client.batches.create.side_effect = RuntimeError("Gemini unavailable")

    monkeypatch.setattr(
        batch_service,
        "get_gemini_client",
        lambda: client,
    )

    with pytest.raises(RuntimeError, match="Gemini unavailable"):
        batch_service.submit_evaluation_batch(
            employee_id="EMP001",
            questions=["What is casual leave?"],
        )

    release_mock.assert_called_once_with(reservation_id)

def test_successful_batch_submission_saves_job(monkeypatch):
    reservation_id = "test-reservation-456"

    monkeypatch.setattr(
        batch_service,
        "estimate_request_cost",
        lambda **kwargs: 0.01,
    )
    monkeypatch.setattr(
        batch_service,
        "reserve_llm_budget",
        lambda **kwargs: reservation_id,
    )

    job = Mock()
    job.name = "batches/test-job-123"

    client = Mock()
    client.batches.create.return_value = job

    monkeypatch.setattr(
        batch_service,
        "get_gemini_client",
        lambda: client,
    )

    connection = Mock()
    connection_context = Mock()
    connection_context.__enter__ = Mock(return_value=connection)
    connection_context.__exit__ = Mock(return_value=False)

    monkeypatch.setattr(
        batch_service,
        "get_database_connection",
        lambda: connection_context,
    )

    result = batch_service.submit_evaluation_batch(
        employee_id="EMP001",
        questions=["What is casual leave?"],
    )

    assert result is job
    connection.execute.assert_called_once()

    saved_values = connection.execute.call_args.args[1]

    assert saved_values[0] == "EMP001"
    assert saved_values[1] == reservation_id
    assert saved_values[2] == "batches/test-job-123"
    assert saved_values[4] == 1

def test_tracking_failure_keeps_budget_reserved(monkeypatch):
    reservation_id = "test-reservation-789"

    monkeypatch.setattr(
        batch_service,
        "estimate_request_cost",
        lambda **kwargs: 0.01,
    )
    monkeypatch.setattr(
        batch_service,
        "reserve_llm_budget",
        lambda **kwargs: reservation_id,
    )

    release_mock = Mock()
    monkeypatch.setattr(
        batch_service,
        "release_daily_budget",
        release_mock,
    )

    job = Mock()
    job.name = "batches/test-job-789"

    client = Mock()
    client.batches.create.return_value = job
    monkeypatch.setattr(
        batch_service,
        "get_gemini_client",
        lambda: client,
    )

    connection_context = Mock()
    connection_context.__enter__ = Mock()
    connection_context.__exit__ = Mock(
        side_effect=RuntimeError("Database unavailable")
    )

    monkeypatch.setattr(
        batch_service,
        "get_database_connection",
        lambda: connection_context,
    )

    with pytest.raises(RuntimeError, match="tracking failed"):
        batch_service.submit_evaluation_batch(
            employee_id="EMP001",
            questions=["What is casual leave?"],
        )

    release_mock.assert_not_called()

def test_batch_job_record_checks_employee_id(monkeypatch):
    fake_connection = Mock()
    fake_connection.execute.return_value.fetchone.return_value = None

    class FakeConnectionContext:
        def __enter__(self):
            return fake_connection

        def __exit__(self, *args):
            return False

    monkeypatch.setattr(
        batch_service,
        "get_database_connection",
        lambda: FakeConnectionContext(),
    )

    result = batch_service.get_batch_job_record(
        employee_id="EMP001",
        batch_id=123,
    )

    assert result is None

    query, parameters = fake_connection.execute.call_args.args

    assert "employee_id = %s" in query
    assert "batch_id = %s" in query
    assert parameters == (123, "EMP001")

def test_calculate_batch_response_costs(monkeypatch):
    usage = {
        "input_tokens": 100,
        "output_tokens": 50,
        "thinking_tokens": 10,
        "cached_tokens": 0,
        "total_tokens": 160,
    }

    response = Mock()
    response.usage_metadata = Mock()

    item = Mock()
    item.error = None
    item.response = response

    job = Mock()
    job.dest.inlined_responses = [item]

    monkeypatch.setattr(
        batch_service,
        "extract_token_usage",
        lambda response: usage,
    )
    monkeypatch.setattr(
        batch_service,
        "calculate_gemini_cost",
        lambda usage, model_name: 0.001,
    )

    results, total_cost = batch_service.calculate_batch_response_costs(
        job,
        "gemini-3.5-flash-lite",
    )

    assert len(results) == 1
    assert results[0]["usage"] == usage
    assert total_cost == 0.001


def test_calculate_batch_response_costs_skips_failed_item():
    failed_item = Mock()
    failed_item.error = "Generation failed"
    failed_item.response = None

    job = Mock()
    job.dest.inlined_responses = [failed_item]

    results, total_cost = batch_service.calculate_batch_response_costs(
        job,
        "gemini-3.5-flash-lite",
    )

    assert len(results) == 1
    assert results[0]["request_status"] == "failed"
    assert results[0]["batch_item_index"] == 0
    assert results[0]["actual_cost"] == 0
    assert total_cost == 0


def test_calculate_batch_response_costs_rejects_missing_data():
    job = Mock()
    job.dest = None

    with pytest.raises(RuntimeError, match="results are not available"):
        batch_service.calculate_batch_response_costs(
            job,
            "gemini-3.5-flash-lite",
        )
def test_log_batch_response_usage(monkeypatch):
    logged_calls = []

    monkeypatch.setattr(
        batch_service,
        "log_llm_usage",
        lambda **kwargs: logged_calls.append(kwargs),
    )

    results = [
        {
            "usage": {
                "input_tokens": 100,
                "output_tokens": 50,
                "thinking_tokens": 10,
                "cached_tokens": 0,
                "total_tokens": 160,
            },
            "actual_cost": 0.001,
            "batch_item_index": 0,
        },
        {
            "usage": {
                "input_tokens": 200,
                "output_tokens": 80,
                "thinking_tokens": 20,
                "cached_tokens": 10,
                "total_tokens": 280,
            },
            "actual_cost": 0.002,
            "batch_item_index": 1,
        },
    ]

    batch_service.log_batch_response_usage(
        batch_id=123,
        employee_id="EMP001",
        model_name="gemini-3.5-flash-lite",
        successful_results=results,
        estimated_cost_usd=0.02,
        question_count=2,
    )

    assert len(logged_calls) == 2
    assert logged_calls[0]["employee_id"] == "EMP001"
    assert logged_calls[0]["estimated_cost_usd"] == 0.01
    assert logged_calls[1]["actual_cost_usd"] == 0.002
    assert logged_calls[1]["request_status"] == "succeeded"