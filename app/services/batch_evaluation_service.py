"""Prepare and submit Gemini batch requests for offline HR evaluations."""

import os

from google.genai import types

from app.services.cost_tracker import (
    log_llm_usage,
    release_daily_budget,
    settle_daily_budget,
)
from app.services.database_service import get_database_connection
from app.services.embedding_service import get_gemini_client
from app.services.llm_gateway import (
    LLMBudgetExceededError,
    calculate_gemini_cost,
    estimate_request_cost,
    extract_token_usage,
    is_llm_kill_switch_enabled,
    reserve_llm_budget,
)


def prepare_evaluation_requests(
    questions: list[str],
) -> list[types.InlinedRequest]:
    """Convert evaluation questions into Gemini batch requests."""

    if not questions:
        raise ValueError("At least one evaluation question is required.")

    requests = []

    for question in questions:
        if not question.strip():
            raise ValueError("Evaluation questions cannot be empty.")

        requests.append(
            types.InlinedRequest(
                contents=question,
                config=types.GenerateContentConfig(
                    temperature=0.1,
                    max_output_tokens=512,
                ),
            )
        )

    return requests

def submit_evaluation_batch(
    employee_id: str,
    questions: list[str],
):
    """Reserve budget, submit an evaluation batch, and track its job."""

    if is_llm_kill_switch_enabled():
        raise RuntimeError("LLM generation is disabled by the kill switch.")

    if not employee_id.strip():
        raise ValueError("Employee ID is required.")

    model = os.getenv(
        "GEMINI_GENERATION_MODEL",
        "gemini-3.5-flash-lite",
    )

    requests = prepare_evaluation_requests(questions)

    estimated_cost = sum(
        (
            estimate_request_cost(
                model_name=model,
                prompt=question,
                max_output_tokens=512,
            )
            for question in questions
        ),
        start=0,
    )

    reservation_id = reserve_llm_budget(
        employee_id=employee_id,
        estimated_cost_usd=estimated_cost,
    )

    if reservation_id is None:
        raise LLMBudgetExceededError(
            "Insufficient daily budget for this evaluation batch."
        )

    try:
        client = get_gemini_client()

        job = client.batches.create(
            model=model,
            src=requests,
            config=types.CreateBatchJobConfig(
                display_name="hr-policy-offline-evaluation",
            ),
        )
    except Exception:
        release_daily_budget(reservation_id)
        raise

    try:
        with get_database_connection() as connection:
            connection.execute(
                """
                INSERT INTO llm_batch_evaluation_jobs (
                    employee_id,
                    reservation_id,
                    gemini_job_name,
                    model_name,
                    question_count,
                    estimated_cost_usd,
                    status
                )
                VALUES (%s, %s, %s, %s, %s, %s, 'submitted')
                """,
                (
                    employee_id,
                    reservation_id,
                    job.name,
                    model,
                    len(questions),
                    estimated_cost,
                ),
            )
    except Exception as error:
        raise RuntimeError(
            f"Gemini job {job.name} was submitted, but database tracking failed. "
            "The budget reservation has been retained."
        ) from error

    return job

def get_batch_job_record(
    employee_id: str,
    batch_id: int,
):
    """Retrieve a batch job belonging to the specified employee."""

    with get_database_connection() as connection:
        return connection.execute(
            """
            SELECT
                batch_id,
                employee_id,
                reservation_id,
                gemini_job_name,
                model_name,
                question_count,
                estimated_cost_usd,
                status
            FROM llm_batch_evaluation_jobs
            WHERE batch_id = %s
              AND employee_id = %s;
            """,
            (batch_id, employee_id),
        ).fetchone()

def update_batch_job_status(
    batch_id: int,
    status: str,
    error_message: str | None = None,
):
    """Update the locally tracked Gemini batch status."""

    allowed_statuses = {
        "submitted",
        "running",
        "succeeded",
        "partially_succeeded",
        "failed",
        "cancelled",
        "expired",
    }

    if status not in allowed_statuses:
        raise ValueError("Invalid batch job status.")

    with get_database_connection() as connection:
        connection.execute(
            """
            UPDATE llm_batch_evaluation_jobs
            SET status = %s,
                error_message = %s,
                updated_at = CURRENT_TIMESTAMP
            WHERE batch_id = %s;
            """,
            (status, error_message, batch_id),
        )

def poll_evaluation_batch(
    employee_id: str,
    batch_id: int,
):
    """Retrieve the latest status of an employee's Gemini batch job."""

    record = get_batch_job_record(
        employee_id=employee_id,
        batch_id=batch_id,
    )

    if record is None:
        raise ValueError("Batch job not found for this employee.")

    (
        _,
        _,
        _,
        gemini_job_name,
        _,
        _,
        _,
        local_status,
    ) = record

    if local_status in {
        "succeeded",
        "partially_succeeded",
        "failed",
        "cancelled",
        "expired",
    }:
        return {
            "batch_id": batch_id,
            "status": local_status,
        }

    client = get_gemini_client()

    job = client.batches.get(name=gemini_job_name)

    state = str(job.state).upper().split(".")[-1]

    if state in {
        "JOB_STATE_QUEUED",
        "JOB_STATE_PENDING",
        "JOB_STATE_RUNNING",
        "JOB_STATE_PAUSED",
        "JOB_STATE_CANCELLING",
        "JOB_STATE_UPDATING",
    }:
        update_batch_job_status(
            batch_id=batch_id,
            status="running",
        )

        return {
            "batch_id": batch_id,
            "status": "running",
        }

    if state == "JOB_STATE_FAILED":
        update_batch_job_status(
            batch_id=batch_id,
            status="failed",
            error_message=str(job.error),
        )

        release_daily_budget(record[2])

        return {
            "batch_id": batch_id,
            "status": "failed",
        }

    if state == "JOB_STATE_CANCELLED":
        update_batch_job_status(
            batch_id=batch_id,
            status="cancelled",
        )

        release_daily_budget(record[2])

        return {
            "batch_id": batch_id,
            "status": "cancelled",
        }

    if state == "JOB_STATE_EXPIRED":
        update_batch_job_status(
            batch_id=batch_id,
            status="expired",
        )

        release_daily_budget(record[2])

        return {
            "batch_id": batch_id,
            "status": "expired",
        }

    if state == "JOB_STATE_SUCCEEDED":
        return settle_completed_batch(
            batch_id=record[0],
            employee_id=record[1],
            reservation_id=record[2],
            model_name=record[4],
            question_count=record[5],
            estimated_cost_usd=record[6],
            job=job,
        )

    if state == "JOB_STATE_PARTIALLY_SUCCEEDED":
        raise NotImplementedError(
            "Partial batch result accounting is not implemented yet."
        )

    raise RuntimeError(f"Unknown Gemini batch state: {state}")

def calculate_batch_response_costs(job, model_name: str):
    """Extract usage and cost from every batch response."""

    if job.dest is None or job.dest.inlined_responses is None:
        raise RuntimeError("Gemini batch results are not available.")

    responses = job.dest.inlined_responses

    if not responses:
        raise RuntimeError("Gemini returned no batch responses.")

    results = []
    total_actual_cost = 0

    for item_index, item in enumerate(responses):
        if item.error is not None:
            results.append(
                {
                    "usage": {
                        "input_tokens": 0,
                        "output_tokens": 0,
                        "thinking_tokens": 0,
                        "cached_tokens": 0,
                        "total_tokens": 0,
                    },
                    "actual_cost": 0,
                    "batch_item_index": item_index,
                    "request_status": "failed",
                }
            )
            continue

        if item.response is None:
            raise RuntimeError(
                "A batch response has no result or error information."
            )

        usage = extract_token_usage(item.response)

        actual_cost = calculate_gemini_cost(
            usage=usage,
            model_name=model_name,
        )

        results.append(
            {
                "usage": usage,
                "actual_cost": actual_cost,
                "batch_item_index": item_index,
                "request_status": "succeeded",
            }
        )

        total_actual_cost += actual_cost

    return results, total_actual_cost
def log_batch_response_usage(
    batch_id: int,
    employee_id: str,
    model_name: str,
    successful_results: list[dict],
    estimated_cost_usd,
    question_count: int,
):
    """Log token usage for each successful batch response."""

    if question_count <= 0:
        raise ValueError("Question count must be positive.")

    estimated_per_question = estimated_cost_usd / question_count

    for result in successful_results:
        usage = result["usage"]

        log_llm_usage(
            employee_id=employee_id,
            model_name=model_name,
            input_tokens=usage["input_tokens"],
            output_tokens=usage["output_tokens"],
            thinking_tokens=usage["thinking_tokens"],
            cached_tokens=usage["cached_tokens"],
            estimated_cost_usd=estimated_per_question,
            actual_cost_usd=result["actual_cost"],
            request_status="succeeded",
            batch_id=batch_id,
            batch_item_index=result["batch_item_index"],
        )
def settle_completed_batch(
    batch_id: int,
    employee_id: str,
    reservation_id,
    model_name: str,
    question_count: int,
    estimated_cost_usd,
    job,
):
    """Record actual batch usage and settle its reserved budget."""

    successful_results, total_actual_cost = (
        calculate_batch_response_costs(
            job=job,
            model_name=model_name,
        )
    )

    if len(successful_results) != question_count:
        raise RuntimeError(
            "Batch is not fully successful. Partial-result accounting "
            "must be handled separately."
        )

    log_batch_response_usage(
        batch_id=batch_id,
        employee_id=employee_id,
        model_name=model_name,
        successful_results=successful_results,
        estimated_cost_usd=estimated_cost_usd,
        question_count=question_count,
    )

    settled = settle_daily_budget(
        reservation_id=reservation_id,
        actual_cost_usd=total_actual_cost,
    )

    if not settled:
        raise RuntimeError(
            "Batch usage was logged, but its budget reservation "
            "could not be settled."
        )

    update_batch_job_status(
        batch_id=batch_id,
        status="succeeded",
    )

    return {
        "batch_id": batch_id,
        "status": "succeeded",
        "successful_questions": len(successful_results),
        "actual_cost_usd": str(total_actual_cost),
    }