import json
from datetime import date
from decimal import Decimal

from app.services.database_service import get_database_connection
from app.services.notification_service import send_manager_notification
from app.services.working_day_service import calculate_working_days


class LeaveRequestError(Exception):
    """
    Raised when a leave request violates a business rule.
    """

def write_audit_log(
    cursor,
    actor_id: str,
    action: str,
    entity_type: str,
    entity_id: str,
    details: dict,
) -> None:
    """
    Insert an audit record using the current database transaction.
    """

    cursor.execute(
        """
        INSERT INTO audit_logs (
            actor_id,
            action,
            entity_type,
            entity_id,
            details
        )
        VALUES (%s, %s, %s, %s, %s::jsonb)
        """,
        (
            actor_id,
            action,
            entity_type,
            entity_id,
            json.dumps(details),
        ),
    )


def get_leave_balances(employee_id: str) -> list[dict]:
    """
    Retrieve all leave balances belonging to one employee.

    The employee_id must come from the authenticated user,
    not directly from the frontend request.
    """

    connection = get_database_connection()

    try:
        with connection.cursor() as cursor:
            cursor.execute(
                """
                SELECT
                    leave_type,
                    total_days,
                    used_days,
                    available_days
                FROM leave_balances
                WHERE employee_id = %s
                ORDER BY leave_type
                """,
                (employee_id,),
            )

            rows = cursor.fetchall()

        return [
            {
                "leave_type": row[0],
                "total_days": row[1],
                "used_days": row[2],
                "available_days": row[3],
            }
            for row in rows
        ]

    finally:
        connection.close()


def get_database_current_date() -> date:
    """
    Retrieve the current date from PostgreSQL.
    """

    connection = get_database_connection()

    try:
        with connection.cursor() as cursor:
            cursor.execute("SELECT CURRENT_DATE")
            row = cursor.fetchone()

        return row[0]

    finally:
        connection.close()


def calculate_advance_notice_days(
    submitted_date: date,
    start_date: date,
) -> int:
    """
    Count working days strictly between submission date
    and the requested leave start date.
    """

    from datetime import timedelta

    notice_start = submitted_date + timedelta(days=1)
    notice_end = start_date - timedelta(days=1)

    if notice_start > notice_end:
        return 0

    return calculate_working_days(notice_start, notice_end)


def get_employee_leave_details(employee_id: str) -> dict | None:
    """
    Retrieve an active employee and their assigned manager.
    """

    connection = get_database_connection()

    try:
        with connection.cursor() as cursor:
            cursor.execute(
                """
                SELECT
                    e.employee_id,
                    e.manager_id,
                    e.is_active
                FROM employees AS e
                WHERE e.employee_id = %s
                """,
                (employee_id,),
            )

            row = cursor.fetchone()

        if row is None:
            return None

        return {
            "employee_id": row[0],
            "manager_id": row[1],
            "is_active": row[2],
        }

    finally:
        connection.close()


def get_locked_leave_balance(
    cursor,
    employee_id: str,
    leave_type: str,
) -> dict | None:
    """
    Retrieve and lock one employee's leave balance.

    The lock prevents concurrent transactions from using
    the same balance without coordination.
    """

    cursor.execute(
        """
        SELECT
            total_days,
            used_days,
            available_days
        FROM leave_balances
        WHERE employee_id = %s
          AND leave_type = %s
        FOR UPDATE
        """,
        (employee_id, leave_type),
    )

    row = cursor.fetchone()

    if row is None:
        return None

    return {
        "total_days": row[0],
        "used_days": row[1],
        "available_days": row[2],
    }


def get_reserved_leave_days(
    cursor,
    employee_id: str,
    leave_type: str,
) -> Decimal:
    """
    Calculate leave days reserved by pending requests.

    Pending and HR review requests do not deduct the actual
    leave balance, but they are considered during new submissions.
    """

    cursor.execute(
        """
        SELECT COALESCE(SUM(number_of_days), 0)
        FROM leave_requests
        WHERE employee_id = %s
          AND leave_type = %s
          AND status IN ('PENDING', 'HR_REVIEW')
        """,
        (employee_id, leave_type),
    )

    row = cursor.fetchone()

    return row[0]


def determine_leave_request_status(
    leave_type: str,
    number_of_days: int,
    advance_notice_days: int,
) -> str:
    """
    Determine whether a leave request needs manager review
    or HR review based on the policy notice requirements.
    """

    if leave_type == "earned":
        required_notice = 7 if number_of_days > 5 else 3

        if advance_notice_days < required_notice:
            return "HR_REVIEW"

    return "PENDING"


def validate_leave_dates(
    start_date: date,
    end_date: date,
) -> int:
    """
    Validate the requested leave dates and return working-day duration.
    """

    if end_date < start_date:
        raise LeaveRequestError(
            "Leave end date cannot be before the start date."
        )

    number_of_days = calculate_working_days(
        start_date,
        end_date,
    )

    if number_of_days <= 0:
        raise LeaveRequestError(
            "The requested period contains no working days."
        )

    return number_of_days


def validate_employee_for_leave(employee_id: str) -> dict:
    """
    Validate the employee and their assigned manager
    before accepting a leave request.
    """

    employee = get_employee_leave_details(employee_id)

    if employee is None:
        raise LeaveRequestError(
            "Employee account was not found."
        )

    if not employee["is_active"]:
        raise LeaveRequestError(
            "Inactive employees cannot submit leave requests."
        )

    manager_id = employee["manager_id"]

    if manager_id is None:
        raise LeaveRequestError(
            "No reporting manager is assigned to this employee."
        )

    manager = get_employee_leave_details(manager_id)

    if manager is None or not manager["is_active"]:
        raise LeaveRequestError(
            "The assigned manager is unavailable. Please contact HR."
        )

    return employee



def submit_leave_request(
    employee_id: str,
    leave_type: str,
    start_date: date,
    end_date: date,
    reason: str,
) -> dict:
    """
    Validate and submit a leave request.

    The employee ID must come from the authenticated user.
    Leave balance is not deducted during submission.
    """

    allowed_leave_types = {"earned", "sick", "casual"}

    if leave_type not in allowed_leave_types:
        raise LeaveRequestError("Invalid leave type.")

    if not reason or not reason.strip():
        raise LeaveRequestError("A leave reason is required.")

    employee = validate_employee_for_leave(employee_id)

    number_of_days = validate_leave_dates(
        start_date,
        end_date,
    )

    current_date = get_database_current_date()

    advance_notice_days = calculate_advance_notice_days(
        current_date,
        start_date,
    )

    request_status = determine_leave_request_status(
        leave_type,
        number_of_days,
        advance_notice_days,
    )

    connection = get_database_connection()

    try:
        with connection.cursor() as cursor:
            balance = get_locked_leave_balance(
                cursor,
                employee_id,
                leave_type,
            )

            if balance is None:
                raise LeaveRequestError(
                    "No balance exists for the selected leave type."
                )

            reserved_days = get_reserved_leave_days(
                cursor,
                employee_id,
                leave_type,
            )

            effective_available = (
                balance["available_days"] - reserved_days
            )

            if number_of_days > effective_available:
                raise LeaveRequestError(
                    "Insufficient available leave balance."
                )

            cursor.execute(
                """
                INSERT INTO leave_requests (
                    employee_id,
                    manager_id,
                    leave_type,
                    start_date,
                    end_date,
                    number_of_days,
                    reason,
                    status
                )
                VALUES (%s, %s, %s, %s, %s, %s, %s, %s)
                RETURNING
                    request_id,
                    employee_id,
                    manager_id,
                    leave_type,
                    start_date,
                    end_date,
                    number_of_days,
                    reason,
                    status,
                    submitted_at
                """,
                (
                    employee_id,
                    employee["manager_id"],
                    leave_type,
                    start_date,
                    end_date,
                    number_of_days,
                    reason.strip(),
                    request_status,
                ),
            )

            row = cursor.fetchone()

            request = {
                "request_id": row[0],
                "employee_id": row[1],
                "manager_id": row[2],
                "leave_type": row[3],
                "start_date": row[4],
                "end_date": row[5],
                "number_of_days": row[6],
                "reason": row[7],
                "status": row[8],
                "submitted_at": row[9],
            }

            write_audit_log(
                cursor,
                employee_id,
                "LEAVE_REQUEST_SUBMITTED",
                "leave_request",
                str(request["request_id"]),
                {
                    "leave_type": leave_type,
                    "number_of_days": number_of_days,
                    "status": request_status,
                    "manager_id": employee["manager_id"],
                },
            )

        connection.commit()
        send_manager_notification(request)
        return request

    except Exception:
        connection.rollback()
        raise

    finally:
        connection.close()


def get_employee_leave_requests(employee_id: str) -> list[dict]:
    """Return leave request history for one employee."""

    connection = get_database_connection()

    try:
        with connection.cursor() as cursor:
            cursor.execute(
                """
                SELECT
                    request_id,
                    employee_id,
                    manager_id,
                    leave_type,
                    start_date,
                    end_date,
                    number_of_days,
                    reason,
                    status,
                    submitted_at,
                    decided_by,
                    decision_reason,
                    decided_at
                FROM leave_requests
                WHERE employee_id = %s
                ORDER BY submitted_at DESC
                """,
                (employee_id,),
            )

            rows = cursor.fetchall()

        return [
            {
                "request_id": row[0],
                "employee_id": row[1],
                "manager_id": row[2],
                "leave_type": row[3],
                "start_date": row[4],
                "end_date": row[5],
                "number_of_days": row[6],
                "reason": row[7],
                "status": row[8],
                "submitted_at": row[9],
                "decided_by": row[10],
                "decision_reason": row[11],
                "decided_at": row[12],
            }
            for row in rows
        ]

    finally:
        connection.close()



def decide_leave_request(
    request_id: int,
    manager_id: str,
    decision: str,
    decision_reason: str | None = None,
) -> dict:
    """
    Approve or reject a pending leave request.

    The assigned manager is the only person allowed to decide.
    Balance and request locks are acquired in a consistent order.
    Approval deducts leave exactly once.
    """

    if decision not in {"approve", "reject"}:
        raise LeaveRequestError("Invalid leave decision.")

    if decision == "reject" and (
        not decision_reason or not decision_reason.strip()
    ):
        raise LeaveRequestError(
            "A reason is required when rejecting a leave request."
        )

    connection = get_database_connection()

    try:
        with connection.cursor() as cursor:
            # Step 1: Read the request details without locking it.
            # These values help us identify the employee's balance row.
            cursor.execute(
                """
                SELECT employee_id, leave_type
                FROM leave_requests
                WHERE request_id = %s
                  AND manager_id = %s
                """,
                (request_id, manager_id),
            )

            initial_row = cursor.fetchone()

            if initial_row is None:
                raise LeaveRequestError(
                    "Leave request was not found or is not assigned to you."
                )

            employee_id = initial_row[0]
            leave_type = initial_row[1]

            # Step 2: Lock the employee's balance first.
            # Submission uses this same lock order.
            balance = get_locked_leave_balance(
                cursor,
                employee_id,
                leave_type,
            )

            if decision == "approve" and balance is None:
                raise LeaveRequestError("Leave balance was not found.")

            # Step 3: Lock the request after locking the balance.
            # Recheck its manager, employee and leave type.
            cursor.execute(
                """
                SELECT
                    request_id,
                    employee_id,
                    manager_id,
                    leave_type,
                    number_of_days,
                    status
                FROM leave_requests
                WHERE request_id = %s
                  AND manager_id = %s
                FOR UPDATE
                """,
                (request_id, manager_id),
            )

            row = cursor.fetchone()

            if row is None:
                raise LeaveRequestError(
                    "Leave request was not found or is not assigned to you."
                )

            employee_id = row[1]
            assigned_manager_id = row[2]
            leave_type = row[3]
            number_of_days = row[4]
            current_status = row[5]

            if current_status != "PENDING":
                raise LeaveRequestError(
                    "Only pending requests can be decided by a manager."
                )

            if decision == "approve":
                # Ensure the request details did not change between reads.
                if (
                    employee_id != initial_row[0]
                    or leave_type != initial_row[1]
                ):
                    raise LeaveRequestError(
                        "Leave request details changed. Please retry."
                    )

                # Exclude this request because it is being approved now.
                cursor.execute(
                    """
                    SELECT COALESCE(SUM(number_of_days), 0)
                    FROM leave_requests
                    WHERE employee_id = %s
                      AND leave_type = %s
                      AND status IN ('PENDING', 'HR_REVIEW')
                      AND request_id <> %s
                    """,
                    (employee_id, leave_type, request_id),
                )

                reserved_row = cursor.fetchone()
                other_reserved_days = reserved_row[0]

                effective_available = (
                    balance["available_days"] - other_reserved_days
                )

                if effective_available < number_of_days:
                    raise LeaveRequestError(
                        "Insufficient available leave after accounting "
                        "for other pending requests."
                    )

                cursor.execute(
                    """
                    UPDATE leave_balances
                    SET used_days = used_days + %s,
                        updated_at = NOW()
                    WHERE employee_id = %s
                      AND leave_type = %s
                    """,
                    (number_of_days, employee_id, leave_type),
                )

                new_status = "APPROVED"

            else:
                new_status = "REJECTED"

            final_reason = (
                decision_reason.strip()
                if decision == "reject"
                else None
            )

            cursor.execute(
                """
                UPDATE leave_requests
                SET status = %s,
                    decided_at = NOW(),
                    decided_by = %s,
                    decision_reason = %s
                WHERE request_id = %s
                """,
                (new_status, manager_id, final_reason, request_id),
            )

            write_audit_log(
                cursor,
                manager_id,
                f"LEAVE_REQUEST_{new_status}",
                "leave_request",
                str(request_id),
                {
                    "employee_id": employee_id,
                    "manager_id": assigned_manager_id,
                    "leave_type": leave_type,
                    "number_of_days": str(number_of_days),
                    "status": new_status,
                },
            )

        connection.commit()

        return {
            "request_id": request_id,
            "employee_id": employee_id,
            "manager_id": assigned_manager_id,
            "status": new_status,
            "decided_by": manager_id,
        }

    except Exception:
        connection.rollback()
        raise

    finally:
        connection.close()


def get_manager_pending_leave_requests(manager_id: str) -> list[dict]:
    """Return pending leave requests assigned to one manager."""
    connection = get_database_connection()

    try:
        with connection.cursor() as cursor:
            cursor.execute(
                """
                SELECT
                    request_id,
                    employee_id,
                    manager_id,
                    leave_type,
                    start_date,
                    end_date,
                    number_of_days,
                    reason,
                    status,
                    submitted_at,
                    decided_by,
                    decision_reason,
                    decided_at
                FROM leave_requests
                WHERE manager_id = %s
                  AND status IN ('PENDING', 'HR_REVIEW')
                ORDER BY submitted_at DESC
                """,
                (manager_id,),
            )
            rows = cursor.fetchall()

        return [
            {
                "request_id": row[0],
                "employee_id": row[1],
                "manager_id": row[2],
                "leave_type": row[3],
                "start_date": row[4],
                "end_date": row[5],
                "number_of_days": row[6],
                "reason": row[7],
                "status": row[8],
                "submitted_at": row[9],
                "decided_by": row[10],
                "decision_reason": row[11],
                "decided_at": row[12],
            }
            for row in rows
        ]
    finally:
        connection.close()
