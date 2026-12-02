
from unittest.mock import MagicMock, patch

import pytest

from app.services.policy_topic_service import (
    find_restricted_topic,
    normalize_text,
)

DISCIPLINARY_PHRASES = [
    "disciplinary action",
    "employee misconduct",
    "workplace violations",
    "misconduct investigation",
    "breach of workplace rules",
    "disciplinary policy",
    "disciplinary policies",
    "discipline policy",
    "disciplinary process",
    "employee discipline",
    "misconduct policy",
]


def test_normalize_text():
    """Text normalization should handle case and punctuation."""
    assert normalize_text("Workplace MISCONDUCT!") == "workplace misconduct"


@pytest.mark.parametrize(
    ("question", "expected_topic"),
    [
        (
            "What disciplinary procedures apply to employees?",
            "disciplinary_procedures",
        ),
        (
            "How should managers handle employee misconduct?",
            "disciplinary_procedures",
        ),
        (
            "What is the disciplinary policy?",
            "disciplinary_procedures",
        ),
        (
            "What are the disciplinary policies?",
            "disciplinary_procedures",
        ),
        (
            "Explain the discipline policy.",
            "disciplinary_procedures",
        ),
        (
            "What is the disciplinary process?",
            "disciplinary_procedures",
        ),
        (
            "What does employee discipline mean?",
            "disciplinary_procedures",
        ),
        (
            "What is the misconduct policy?",
            "disciplinary_procedures",
        ),
        (
            "How is an employee performance review conducted?",
            "performance_management",
        ),
        (
            "How do managers approve employee leave?",
            "manager_leave_approval",
        ),
    ],
)
def test_employee_is_blocked_from_manager_topics(
    question,
    expected_topic,
):
    """Employees must not access manager-only topics."""
    mock_connection = MagicMock()
    mock_cursor = MagicMock()

    mock_connection.cursor.return_value.__enter__.return_value = mock_cursor
    mock_cursor.fetchall.return_value = [
        (
            "disciplinary_procedures",
            "Disciplinary Procedures",
            DISCIPLINARY_PHRASES,
            "POL-012",
            "manager",
        ),
        (
            "performance_management",
            "Performance Management",
            [
                "performance review",
                "performance improvement plan",
                "poor employee performance",
                "performance evaluation",
                "employee appraisal",
            ],
            "POL-011",
            "manager",
        ),
        (
            "manager_leave_approval",
            "Manager Leave Approval",
            [
                "approve employee leave",
                "reject leave request",
                "manager leave approval",
                "leave approval responsibilities",
                "review employee leave requests",
            ],
            "POL-010",
            "manager",
        ),
    ]

    with patch(
        "app.services.policy_topic_service.get_database_connection",
        return_value=mock_connection,
    ):
        result = find_restricted_topic(question, "employee")

    assert result is not None
    assert result["topic_key"] == expected_topic
    mock_connection.close.assert_called_once()


@pytest.mark.parametrize("role", ["manager", "hr_admin"])
def test_authorized_roles_can_access_manager_topics(role):
    """Managers and HR admins should not be blocked."""
    mock_connection = MagicMock()
    mock_cursor = MagicMock()

    mock_connection.cursor.return_value.__enter__.return_value = mock_cursor
    mock_cursor.fetchall.return_value = [
        (
            "disciplinary_procedures",
            "Disciplinary Procedures",
            DISCIPLINARY_PHRASES,
            "POL-012",
            "manager",
        )
    ]

    with patch(
        "app.services.policy_topic_service.get_database_connection",
        return_value=mock_connection,
    ):
        result = find_restricted_topic(
            "What is the disciplinary policy?",
            role,
        )

    assert result is None
    mock_connection.close.assert_called_once()


def test_employee_can_ask_about_sick_leave():
    """Ordinary employee policy questions should not be blocked."""
    mock_connection = MagicMock()
    mock_cursor = MagicMock()

    mock_connection.cursor.return_value.__enter__.return_value = mock_cursor
    mock_cursor.fetchall.return_value = [
        (
            "disciplinary_procedures",
            "Disciplinary Procedures",
            DISCIPLINARY_PHRASES,
            "POL-012",
            "manager",
        )
    ]

    with patch(
        "app.services.policy_topic_service.get_database_connection",
        return_value=mock_connection,
    ):
        result = find_restricted_topic(
            "How do I apply for sick leave?",
            "employee",
        )

    assert result is None


def test_invalid_role_is_rejected():
    """Unknown roles must not be accepted."""
    with pytest.raises(ValueError, match="Invalid user role"):
        find_restricted_topic(
            "What disciplinary procedures apply?",
            "unknown",
        )
