
from datetime import UTC, date, datetime
from decimal import Decimal

import pytest

from app.services.leave_service import (
    LeaveRequestError,
    decide_leave_request,
    get_employee_leave_requests,
    get_manager_pending_leave_requests,
)


def test_invalid_leave_decision_is_rejected():
    with pytest.raises(LeaveRequestError, match="Invalid leave decision"):
        decide_leave_request(
            request_id=1,
            manager_id="MGR001",
            decision="cancel",
        )


def test_rejection_without_reason_is_rejected():
    with pytest.raises(
        LeaveRequestError,
        match="A reason is required when rejecting",
    ):
        decide_leave_request(
            request_id=1,
            manager_id="MGR001",
            decision="reject",
            decision_reason="   ",
        )


def test_rejection_with_reason_passes_initial_validation(monkeypatch):
    def fake_database_connection():
        raise RuntimeError("Database connection reached")

    monkeypatch.setattr(
        "app.services.leave_service.get_database_connection",
        fake_database_connection,
    )

    with pytest.raises(
        RuntimeError,
        match="Database connection reached",
    ):
        decide_leave_request(
            request_id=1,
            manager_id="MGR001",
            decision="reject",
            decision_reason="Team workload is too high.",
        )


def test_approval_passes_initial_validation(monkeypatch):
    def fake_database_connection():
        raise RuntimeError("Database connection reached")

    monkeypatch.setattr(
        "app.services.leave_service.get_database_connection",
        fake_database_connection,
    )

    with pytest.raises(
        RuntimeError,
        match="Database connection reached",
    ):
        decide_leave_request(
            request_id=1,
            manager_id="MGR001",
            decision="approve",
        )


def test_another_manager_cannot_decide_request(monkeypatch):
    class FakeCursor:
        def execute(self, query, params):
            self.params = params

        def fetchone(self):
            # Simulate that no request belongs to MGR002.
            return None

    class FakeConnection:
        def __init__(self):
            self.cursor_instance = FakeCursor()

        def cursor(self):
            return self

        def __enter__(self):
            return self.cursor_instance

        def __exit__(self, exc_type, exc_value, traceback):
            return False

        def rollback(self):
            pass

        def close(self):
            pass

    monkeypatch.setattr(
        "app.services.leave_service.get_database_connection",
        lambda: FakeConnection(),
    )

    with pytest.raises(
        LeaveRequestError,
        match="not found or is not assigned to you",
    ):
        decide_leave_request(
            request_id=2,
            manager_id="MGR002",
            decision="approve",
        )


def test_already_approved_request_cannot_be_approved_again(monkeypatch):
    class FakeCursor:
        def execute(self, query, params):
            pass

        def fetchone(self):
            return (
                2,              # request_id
                "EMP001",       # employee_id
                "MGR001",       # manager_id
                "earned",       # leave_type
                2,              # number_of_days
                "APPROVED",     # current status
            )

    class FakeConnection:
        def cursor(self):
            return self

        def __enter__(self):
            return FakeCursor()

        def __exit__(self, exc_type, exc_value, traceback):
            return False

        def rollback(self):
            pass

        def close(self):
            pass

    monkeypatch.setattr(
        "app.services.leave_service.get_database_connection",
        lambda: FakeConnection(),
    )

    with pytest.raises(
        LeaveRequestError,
        match="Only pending requests can be decided",
    ):
        decide_leave_request(
            request_id=2,
            manager_id="MGR001",
            decision="approve",
        )


def test_rejection_does_not_check_or_deduct_leave_balance(monkeypatch):
    class FakeCursor:
        def __init__(self):
            self.executed_queries = []

        def execute(self, query, params):
            self.executed_queries.append(query)

        def fetchone(self):
            return (
                3,
                "EMP001",
                "MGR001",
                "earned",
                2,
                "PENDING",
            )

    class FakeConnection:
        def __init__(self):
            self.fake_cursor = FakeCursor()

        def cursor(self):
            return self

        def __enter__(self):
            return self.fake_cursor

        def __exit__(self, exc_type, exc_value, traceback):
            return False

        def commit(self):
            pass

        def rollback(self):
            pass

        def close(self):
            pass

    fake_connection = FakeConnection()

    monkeypatch.setattr(
        "app.services.leave_service.get_database_connection",
        lambda: fake_connection,
    )

    monkeypatch.setattr(
        "app.services.leave_service.write_audit_log",
        lambda *args, **kwargs: None,
    )

    result = decide_leave_request(
        request_id=3,
        manager_id="MGR001",
        decision="reject",
        decision_reason="Team workload is too high.",
    )

    assert result["status"] == "REJECTED"

    executed_sql = " ".join(fake_connection.fake_cursor.executed_queries)

    assert "UPDATE leave_balances" not in executed_sql
    assert "SELECT total_days" not in executed_sql




def test_approval_deducts_leave_balance(monkeypatch):
    class FakeCursor:
        def __init__(self):
            self.executed_queries = []
            self.fetchone_call_count = 0

        def execute(self, query, params):
            self.executed_queries.append(query)

        def fetchone(self):
            self.fetchone_call_count += 1

            if self.fetchone_call_count == 1:
                return ("EMP001", "earned")

            if self.fetchone_call_count == 2:
                return (
                    4,
                    "EMP001",
                    "MGR001",
                    "earned",
                    Decimal("2.00"),
                    "PENDING",
                )

            if self.fetchone_call_count == 3:
                return (Decimal("1.00"),)

            return None

    class FakeConnection:
        def __init__(self):
            self.fake_cursor = FakeCursor()

        def cursor(self):
            return self

        def __enter__(self):
            return self.fake_cursor

        def __exit__(self, exc_type, exc_value, traceback):
            return False

        def commit(self):
            pass

        def rollback(self):
            pass

        def close(self):
            pass

    fake_connection = FakeConnection()

    monkeypatch.setattr(
        "app.services.leave_service.get_database_connection",
        lambda: fake_connection,
    )

    monkeypatch.setattr(
        "app.services.leave_service.get_locked_leave_balance",
        lambda cursor, employee_id, leave_type: {
            "total_days": Decimal("20.00"),
            "used_days": Decimal("2.00"),
            "available_days": Decimal("18.00"),
        },
    )

    monkeypatch.setattr(
        "app.services.leave_service.write_audit_log",
        lambda *args, **kwargs: None,
    )

    result = decide_leave_request(
        request_id=4,
        manager_id="MGR001",
        decision="approve",
    )

    assert result["status"] == "APPROVED"

    executed_sql = " ".join(fake_connection.fake_cursor.executed_queries)

    assert "UPDATE leave_balances" in executed_sql


def test_approval_rejected_when_other_requests_reserve_balance(monkeypatch):
    class FakeCursor:
        def __init__(self):
            self.fetchone_call_count = 0

        def execute(self, query, params):
            pass

        def fetchone(self):
            self.fetchone_call_count += 1

            if self.fetchone_call_count == 1:
                return ("EMP001", "earned")

            if self.fetchone_call_count == 2:
                return (
                    5,
                    "EMP001",
                    "MGR001",
                    "earned",
                    Decimal("2.00"),
                    "PENDING",
                )

            if self.fetchone_call_count == 3:
                return (Decimal("4.00"),)

            return None

    class FakeConnection:
        def __init__(self):
            self.fake_cursor = FakeCursor()
            self.committed = False

        def cursor(self):
            return self

        def __enter__(self):
            return self.fake_cursor

        def __exit__(self, exc_type, exc_value, traceback):
            return False

        def commit(self):
            self.committed = True

        def rollback(self):
            pass

        def close(self):
            pass

    fake_connection = FakeConnection()

    monkeypatch.setattr(
        "app.services.leave_service.get_database_connection",
        lambda: fake_connection,
    )

    monkeypatch.setattr(
        "app.services.leave_service.get_locked_leave_balance",
        lambda cursor, employee_id, leave_type: {
            "total_days": Decimal("20.00"),
            "used_days": Decimal("15.00"),
            "available_days": Decimal("5.00"),
        },
    )

    with pytest.raises(
        LeaveRequestError,
        match="Insufficient available leave after accounting",
    ):
        decide_leave_request(
            request_id=5,
            manager_id="MGR001",
            decision="approve",
        )

    assert fake_connection.committed is False


def _make_fake_decision_connection(fetch_results):
    class FakeCursor:
        def __init__(self):
            self.results = list(fetch_results)
            self.executed = []

        def execute(self, query, params):
            self.executed.append((query, params))

        def fetchone(self):
            if self.results:
                return self.results.pop(0)
            return None

    class FakeConnection:
        def __init__(self):
            self.fake_cursor = FakeCursor()
            self.committed = False
            self.rolled_back = False

        def cursor(self):
            return self

        def __enter__(self):
            return self.fake_cursor

        def __exit__(self, exc_type, exc_value, traceback):
            return False

        def commit(self):
            self.committed = True

        def rollback(self):
            self.rolled_back = True

        def close(self):
            pass

    return FakeConnection()


def test_missing_leave_request_cannot_be_decided(monkeypatch):
    connection = _make_fake_decision_connection([None])

    monkeypatch.setattr(
        "app.services.leave_service.get_database_connection",
        lambda: connection,
    )

    with pytest.raises(LeaveRequestError, match="not found"):
        decide_leave_request(999, "MGR001", "approve")


def test_manager_cannot_decide_hr_review_request(monkeypatch):
    connection = _make_fake_decision_connection([
        ("EMP001", "earned"),
        (6, "EMP001", "MGR001", "earned", Decimal(2), "HR_REVIEW"),
    ])

    monkeypatch.setattr(
        "app.services.leave_service.get_database_connection",
        lambda: connection,
    )

    monkeypatch.setattr(
        "app.services.leave_service.get_locked_leave_balance",
        lambda cursor, employee_id, leave_type: {
            "total_days": Decimal(20),
            "used_days": Decimal(0),
            "available_days": Decimal(20),
        },
    )

    with pytest.raises(
        LeaveRequestError,
        match="Only pending requests can be decided",
    ):
        decide_leave_request(6, "MGR001", "approve")


def test_approval_rejected_when_actual_balance_is_insufficient(monkeypatch):
    connection = _make_fake_decision_connection([
        ("EMP001", "earned"),
        (7, "EMP001", "MGR001", "earned", Decimal(2), "PENDING"),
        (Decimal(0),),
    ])

    monkeypatch.setattr(
        "app.services.leave_service.get_database_connection",
        lambda: connection,
    )

    monkeypatch.setattr(
        "app.services.leave_service.get_locked_leave_balance",
        lambda cursor, employee_id, leave_type: {
            "total_days": Decimal(20),
            "used_days": Decimal(19),
            "available_days": Decimal(1),
        },
    )

    with pytest.raises(
        LeaveRequestError,
        match="Insufficient available leave",
    ):
        decide_leave_request(7, "MGR001", "approve")

    assert not connection.committed

def test_successful_approval_writes_audit_event(monkeypatch):
    connection = _make_fake_decision_connection([
        ("EMP001", "earned"),
        (8, "EMP001", "MGR001", "earned", Decimal(2), "PENDING"),
        (Decimal(0),),
    ])

    audit_events = []

    monkeypatch.setattr(
        "app.services.leave_service.get_database_connection",
        lambda: connection,
    )

    monkeypatch.setattr(
        "app.services.leave_service.get_locked_leave_balance",
        lambda cursor, employee_id, leave_type: {
            "total_days": Decimal(20),
            "used_days": Decimal(0),
            "available_days": Decimal(20),
        },
    )

    monkeypatch.setattr(
        "app.services.leave_service.write_audit_log",
        lambda *args: audit_events.append(args),
    )

    result = decide_leave_request(8, "MGR001", "approve")

    assert result["status"] == "APPROVED"
    assert connection.committed
    assert len(audit_events) == 1
    assert audit_events[0][2] == "LEAVE_REQUEST_APPROVED"

def test_rejection_reason_is_saved_in_database_update(monkeypatch):
    connection = _make_fake_decision_connection([
        ("EMP001", "earned"),
        (9, "EMP001", "MGR001", "earned", Decimal(2), "PENDING"),
    ])

    monkeypatch.setattr(
        "app.services.leave_service.get_database_connection",
        lambda: connection,
    )

    monkeypatch.setattr(
        "app.services.leave_service.get_locked_leave_balance",
        lambda cursor, employee_id, leave_type: {
            "total_days": Decimal(20),
            "used_days": Decimal(0),
            "available_days": Decimal(20),
        },
    )

    monkeypatch.setattr(
        "app.services.leave_service.write_audit_log",
        lambda *args: None,
    )

    reason = "The team workload is too high."

    result = decide_leave_request(
        9,
        "MGR001",
        "reject",
        reason,
    )

    assert result["status"] == "REJECTED"
    assert connection.committed

    update_calls = [
        params
        for query, params in connection.fake_cursor.executed
        if "UPDATE leave_requests" in query
    ]

    assert len(update_calls) == 1
    assert update_calls[0][2] == reason


def test_get_employee_leave_requests_returns_history(monkeypatch):
    from datetime import date, datetime

    class FakeCursor:
        def execute(self, query, params):
            assert "WHERE employee_id = %s" in query
            assert params == ("EMP001",)

        def fetchall(self):
            return [
                (
                    7,
                    "EMP001",
                    "MGR001",
                    "casual",
                    date(2026, 12, 7),
                    date(2026, 12, 7),
                    Decimal("1.00"),
                    "Personal family commitment.",
                    "REJECTED",
                    datetime(2026, 12, 1, tzinfo=UTC),
                    "MGR001",
                    "Insufficient team staffing.",
                    datetime(2026, 12, 2, tzinfo=UTC),
                )
            ]

    class FakeConnection:
        def __init__(self):
            self.closed = False

        def cursor(self):
            class CursorContext:
                def __enter__(self):
                    return FakeCursor()

                def __exit__(self, exc_type, exc_value, traceback):
                    return False

            return CursorContext()

        def close(self):
            self.closed = True

    fake_connection = FakeConnection()

    monkeypatch.setattr(
        "app.services.leave_service.get_database_connection",
        lambda: fake_connection,
    )

    result = get_employee_leave_requests("EMP001")

    assert len(result) == 1
    assert result[0]["request_id"] == 7
    assert result[0]["employee_id"] == "EMP001"
    assert result[0]["status"] == "REJECTED"
    assert result[0]["decided_by"] == "MGR001"
    assert result[0]["decision_reason"] == "Insufficient team staffing."
    assert fake_connection.closed is True


def test_get_employee_leave_requests_returns_empty_list(monkeypatch):
    class FakeCursor:
        def execute(self, query, params):
            assert params == ("EMP999",)

        def fetchall(self):
            return []

    class FakeConnection:
        def cursor(self):
            class CursorContext:
                def __enter__(self):
                    return FakeCursor()

                def __exit__(self, exc_type, exc_value, traceback):
                    return False

            return CursorContext()

        def close(self):
            pass

    monkeypatch.setattr(
        "app.services.leave_service.get_database_connection",
        FakeConnection,
    )

    result = get_employee_leave_requests("EMP999")

    assert result == []


def test_get_manager_pending_leave_requests(monkeypatch):
    class FakeCursor:
        def execute(self, query, params):
            assert params == ("MGR001",)
            assert "WHERE manager_id = %s" in query
            assert "PENDING" in query
            assert "HR_REVIEW" in query

        def fetchall(self):
            return [
                (
                    8,
                    "EMP001",
                    "MGR001",
                    "sick",
                    date(2026, 12, 21),
                    date(2026, 12, 22),
                    Decimal("2.00"),
                    "Personal medical appointment",
                    "PENDING",
                    datetime.now(UTC),
                    None,
                    None,
                    None,
                )
            ]

    class FakeConnection:
        def __init__(self):
            self.closed = False

        def cursor(self):
            class CursorContext:
                def __enter__(self):
                    return FakeCursor()

                def __exit__(self, exc_type, exc_value, traceback):
                    return False

            return CursorContext()

        def close(self):
            self.closed = True

    fake_connection = FakeConnection()

    monkeypatch.setattr(
        "app.services.leave_service.get_database_connection",
        lambda: fake_connection,
    )

    result = get_manager_pending_leave_requests("MGR001")

    assert len(result) == 1
    assert result[0]["request_id"] == 8
    assert result[0]["employee_id"] == "EMP001"
    assert result[0]["manager_id"] == "MGR001"
    assert result[0]["status"] == "PENDING"
    assert fake_connection.closed is True


def test_get_manager_pending_leave_requests_returns_empty_list(monkeypatch):
    class FakeCursor:
        def execute(self, query, params):
            assert params == ("MGR001",)

        def fetchall(self):
            return []

    class FakeConnection:
        def cursor(self):
            class CursorContext:
                def __enter__(self):
                    return FakeCursor()

                def __exit__(self, exc_type, exc_value, traceback):
                    return False

            return CursorContext()

        def close(self):
            pass

    monkeypatch.setattr(
        "app.services.leave_service.get_database_connection",
        FakeConnection,
    )

    result = get_manager_pending_leave_requests("MGR001")

    assert result == []
