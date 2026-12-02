
"""Validated tools used by the HR assistant agent."""

from decimal import Decimal
from typing import Any

from app.api.schemas import LeaveRequestCreate
from app.services.leave_service import (
    get_leave_balances,
    submit_leave_request,
)


def get_leave_balance(employee_id: str) -> dict[str, Any]:
    """Return the authenticated employee's leave balances."""

    balances = get_leave_balances(employee_id)
    for balance in balances:
        for key, value in balance.items():
            if isinstance(value, Decimal):
                balance[key] = float(value)

    return {
        "employee_id": employee_id,
        "balances": balances,
    }


def draft_leave_request(
    employee_id: str,
    request: LeaveRequestCreate,
) -> dict[str, Any]:
    """Submit a validated leave request for manager review.

    This creates a pending or HR-review request.
    It does not approve the request or deduct leave balance.
    """

    result = submit_leave_request(
        employee_id=employee_id,
        leave_type=request.leave_type,
        start_date=request.start_date,
        end_date=request.end_date,
        reason=request.reason,
    )

    return result
