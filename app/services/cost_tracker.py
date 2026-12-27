from datetime import date
from decimal import Decimal
from uuid import UUID

from app.services.database_service import get_database_connection


def calculate_token_cost(
    input_tokens: int,
    output_tokens: int,
    input_rate_per_million: Decimal,
    output_rate_per_million: Decimal,
) -> Decimal:
    """Calculate estimated generation cost in USD."""
    if input_tokens < 0 or output_tokens < 0:
        raise ValueError("Token counts cannot be negative.")

    input_rate = Decimal(str(input_rate_per_million))
    output_rate = Decimal(str(output_rate_per_million))

    if input_rate < 0 or output_rate < 0:
        raise ValueError("Token rates cannot be negative.")

    input_cost = Decimal(input_tokens) * input_rate / Decimal(1000000)
    output_cost = Decimal(output_tokens) * output_rate / Decimal(1000000)

    return input_cost + output_cost


def reserve_daily_budget(
    employee_id: str,
    estimated_cost_usd: Decimal,
    daily_limit_usd: Decimal,
) -> UUID | None:
    """Reserve budget and return a unique reservation ID."""

    if estimated_cost_usd <= 0 or daily_limit_usd <= 0:
        raise ValueError("Budget amounts must be positive.")

    today = date.today()

    with get_database_connection() as connection, connection.cursor() as cursor:
        cursor.execute(
            """
                INSERT INTO user_daily_budgets (
                    employee_id,
                    budget_date,
                    budget_limit_usd
                )
                VALUES (%s, %s, %s)
                ON CONFLICT (employee_id, budget_date)
                DO NOTHING;
                """,
            (employee_id, today, daily_limit_usd),
        )

        cursor.execute(
            """
                UPDATE user_daily_budgets
                SET reserved_usd = reserved_usd + %s,
                    updated_at = NOW()
                WHERE employee_id = %s
                  AND budget_date = %s
                  AND budget_limit_usd = %s
                  AND reserved_usd + spent_usd + %s
                      <= budget_limit_usd;
                """,
            (
                estimated_cost_usd,
                employee_id,
                today,
                daily_limit_usd,
                estimated_cost_usd,
            ),
        )

        if cursor.rowcount != 1:
            return None

        cursor.execute(
            """
                INSERT INTO llm_budget_reservations (
                    employee_id,
                    budget_date,
                    reserved_cost_usd
                )
                VALUES (%s, %s, %s)
                RETURNING reservation_id;
                """,
            (employee_id, today, estimated_cost_usd),
        )

        return cursor.fetchone()[0]


def settle_daily_budget(
    reservation_id: UUID,
    actual_cost_usd: Decimal,
) -> bool:
    """Convert one reservation into actual spending."""

    if actual_cost_usd < 0:
        raise ValueError("Actual cost cannot be negative.")

    with get_database_connection() as connection, connection.cursor() as cursor:
        cursor.execute(
            """
                SELECT employee_id, budget_date, reserved_cost_usd
                FROM llm_budget_reservations
                WHERE reservation_id = %s
                  AND status = 'reserved'
                FOR UPDATE;
                """,
            (reservation_id,),
        )

        reservation = cursor.fetchone()

        if reservation is None:
            return False

        employee_id, budget_date, reserved_cost = reservation



        cursor.execute(
            """
                UPDATE user_daily_budgets
                SET reserved_usd = reserved_usd - %s,
                    spent_usd = spent_usd + %s,
                    updated_at = NOW()
                WHERE employee_id = %s
                  AND budget_date = %s
                  AND reserved_usd >= %s;
                """,
            (
                reserved_cost,
                actual_cost_usd,
                employee_id,
                budget_date,
                reserved_cost,
            ),
        )

        if cursor.rowcount != 1:
            raise RuntimeError("Could not settle budget.")

        cursor.execute(
            """
                UPDATE llm_budget_reservations
                SET status = 'settled',
                    updated_at = NOW()
                WHERE reservation_id = %s;
                """,
            (reservation_id,),
        )

        return True


def release_daily_budget(reservation_id: UUID) -> bool:
    """Release one reservation after a failed request."""

    with get_database_connection() as connection, connection.cursor() as cursor:
        cursor.execute(
            """
                SELECT employee_id, budget_date, reserved_cost_usd
                FROM llm_budget_reservations
                WHERE reservation_id = %s
                  AND status = 'reserved'
                FOR UPDATE;
                """,
            (reservation_id,),
        )

        reservation = cursor.fetchone()

        if reservation is None:
            return False

        employee_id, budget_date, reserved_cost = reservation

        cursor.execute(
            """
                UPDATE user_daily_budgets
                SET reserved_usd = reserved_usd - %s,
                    updated_at = NOW()
                WHERE employee_id = %s
                  AND budget_date = %s
                  AND reserved_usd >= %s;
                """,
            (
                reserved_cost,
                employee_id,
                budget_date,
                reserved_cost,
            ),
        )

        if cursor.rowcount != 1:
            raise RuntimeError("Could not release budget.")

        cursor.execute(
            """
                UPDATE llm_budget_reservations
                SET status = 'released',
                    updated_at = NOW()
                WHERE reservation_id = %s;
                """,
            (reservation_id,),
        )

        return True


def log_llm_usage(
    employee_id: str,
    model_name: str,
    input_tokens: int,
    output_tokens: int,
    thinking_tokens: int,
    cached_tokens: int,
    estimated_cost_usd: Decimal,
    actual_cost_usd: Decimal,
    request_status: str,
    batch_id: int | None = None,
    batch_item_index: int | None = None,
) -> None:
    """Save token usage and estimated cost."""

    if min(
        input_tokens,
        output_tokens,
        thinking_tokens,
        cached_tokens,
    ) < 0:
        raise ValueError("Token counts cannot be negative.")

    if estimated_cost_usd < 0 or actual_cost_usd < 0:
        raise ValueError("Cost values cannot be negative.")

    if (batch_id is None) != (batch_item_index is None):
        raise ValueError("Batch ID and item index must be provided together.")

    if batch_item_index is not None and batch_item_index < 0:
        raise ValueError("Batch item index cannot be negative.")

    total_tokens = input_tokens + output_tokens

    with get_database_connection() as connection, connection.cursor() as cursor:
        cursor.execute(
            """
                INSERT INTO llm_usage_logs (
                    employee_id,
                    model_name,
                    input_tokens,
                    output_tokens,
                    thinking_tokens,
                    cached_tokens,
                    total_tokens,
                    estimated_cost_usd,
                    actual_cost_usd,
                    request_status,
                    batch_id,
                    batch_item_index
                )
                VALUES (
                    %s, %s, %s, %s, %s, %s,
                    %s, %s, %s, %s, %s, %s
                )
                ON CONFLICT (batch_id, batch_item_index)
                WHERE batch_id IS NOT NULL
                DO NOTHING;
            """,
            (
                employee_id,
                model_name,
                input_tokens,
                output_tokens,
                thinking_tokens,
                cached_tokens,
                total_tokens,
                estimated_cost_usd,
                actual_cost_usd,
                request_status,
                batch_id,
                batch_item_index,
            ),
        )
