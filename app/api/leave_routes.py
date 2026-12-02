
from fastapi import APIRouter, Depends, HTTPException, status

from app.api.dependencies import get_current_user, require_roles
from app.api.schemas import (
    LeaveBalanceResponse,
    LeaveDecisionRequest,
    LeaveRequestCreate,
    LeaveRequestHistoryResponse,
    LeaveRequestResponse,
)
from app.services.leave_service import (
    LeaveRequestError,
    decide_leave_request,
    get_employee_leave_requests,
    get_leave_balances,
    get_manager_pending_leave_requests,
    submit_leave_request,
)

router = APIRouter(prefix="/leave", tags=["Leave Management"])


@router.get("/balance", response_model=list[LeaveBalanceResponse])
def read_leave_balance(
    current_user: dict = Depends(get_current_user),
):
    """Return leave balances for the authenticated employee."""

    try:
        balances = get_leave_balances(
            employee_id=current_user["employee_id"],
        )

        if not balances:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="No leave balances found for this employee.",
            )

        return balances

    except HTTPException:
        raise

    except Exception as exc:
        raise HTTPException(
            status_code=status.HTTP_503_SERVICE_UNAVAILABLE,
            detail="The leave balance service is temporarily unavailable.",
        ) from exc

@router.get(
    "/requests",
    response_model=list[LeaveRequestHistoryResponse],
)
def read_leave_requests(
    current_user: dict = Depends(get_current_user),
):
    """Return leave request history for the authenticated employee."""

    try:
        return get_employee_leave_requests(
            employee_id=current_user["employee_id"],
        )

    except Exception as exc:
        raise HTTPException(
            status_code=status.HTTP_503_SERVICE_UNAVAILABLE,
            detail="The leave request history service is temporarily unavailable.",
        ) from exc




@router.post(
    "/requests",
    response_model=LeaveRequestResponse,
    status_code=status.HTTP_201_CREATED,
)
def create_leave_request(
    request: LeaveRequestCreate,
    current_user: dict = Depends(get_current_user),
):
    """Submit a leave request for the authenticated employee."""

    try:
        return submit_leave_request(
            employee_id=current_user["employee_id"],
            leave_type=request.leave_type,
            start_date=request.start_date,
            end_date=request.end_date,
            reason=request.reason,
        )

    except LeaveRequestError as exc:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=str(exc),
        ) from exc

    except Exception as exc:
        raise HTTPException(
            status_code=status.HTTP_503_SERVICE_UNAVAILABLE,
            detail="The leave request service is temporarily unavailable.",
        ) from exc


@router.post(
    "/requests/{request_id}/decision",
    dependencies=[Depends(require_roles("manager"))],
)
def review_leave_request(
    request_id: int,
    decision: str,
    request: LeaveDecisionRequest,
    current_user: dict = Depends(get_current_user),
):
    """Allow the assigned manager to approve or reject a leave request."""

    try:
        result = decide_leave_request(
            request_id=request_id,
            manager_id=current_user["employee_id"],
            decision=decision,
            decision_reason=request.decision_reason,
        )

        return result

    except LeaveRequestError as exc:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=str(exc),
        ) from exc

    except Exception as exc:
        raise HTTPException(
            status_code=status.HTTP_503_SERVICE_UNAVAILABLE,
            detail="The leave decision service is temporarily unavailable.",
        ) from exc

@router.get(
    "/manager/pending",
    response_model=list[LeaveRequestHistoryResponse],
    dependencies=[Depends(require_roles("manager"))],
)
def read_manager_pending_leave_requests(
    current_user: dict = Depends(get_current_user),
):
    """Return pending leave requests assigned to the authenticated manager."""

    try:
        return get_manager_pending_leave_requests(
            manager_id=current_user["employee_id"],
        )

    except Exception as exc:
        raise HTTPException(
            status_code=status.HTTP_503_SERVICE_UNAVAILABLE,
            detail="The manager leave request service is temporarily unavailable.",
        ) from exc
