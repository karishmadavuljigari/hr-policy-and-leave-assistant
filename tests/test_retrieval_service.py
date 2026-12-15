
from unittest.mock import patch

import pytest

from app.rag.retrieval_service import search_policy_chunks


@patch("app.rag.retrieval_service.register_vector")
@patch("app.rag.retrieval_service.embed_query")
def test_employee_can_retrieve_employee_policies(mock_embed, mock_register):
    """Employees should receive employee-level policy chunks."""

    mock_embed.return_value = [0.1] * 1536

    with patch("app.rag.retrieval_service.psycopg.connect") as mock_connect:
        mock_connection = mock_connect.return_value
        mock_cursor = (
            mock_connection.cursor.return_value.__enter__.return_value
        )

        mock_cursor.fetchall.return_value = [
            (
                "POL-001",
                "Earned Leave Policy",
                "Annual Leave Allocation",
                "Employees receive 20 earned leave days.",
                "employee",
                0.2,
                180
            )
        ]

        results = search_policy_chunks(
            "How many earned leave days do employees receive?",
            "employee",
        )

    assert len(results) == 1
    assert results[0]["document_id"] == "POL-001"
    assert results[0]["access_level"] == "employee"
    mock_embed.assert_called_once()
    mock_register.assert_called_once()


@patch("app.rag.retrieval_service.register_vector")
@patch("app.rag.retrieval_service.embed_query")
def test_employee_query_filters_manager_policies(mock_embed, mock_register):
    """The employee retrieval SQL must enforce access restrictions."""

    mock_embed.return_value = [0.1] * 1536

    with patch("app.rag.retrieval_service.psycopg.connect") as mock_connect:
        mock_connection = mock_connect.return_value
        mock_cursor = (
            mock_connection.cursor.return_value.__enter__.return_value
        )
        mock_cursor.fetchall.return_value = []

        results = search_policy_chunks(
            "Explain disciplinary procedures.",
            "employee",
            limit=20,
        )

        sql = mock_cursor.execute.call_args.args[0]
        parameters = mock_cursor.execute.call_args.args[1]

    assert results == []
    assert "pc.access_level = 'employee'" in sql
    assert "pc.access_level = 'manager'" in sql
    assert parameters[1] == "employee"
    assert parameters[2] == 20
    mock_register.assert_called_once()


def test_invalid_role_is_rejected_before_embedding():
    """Unknown roles must be rejected before external work."""

    with (
        patch("app.rag.retrieval_service.embed_query") as mock_embed,
        pytest.raises(ValueError, match="Invalid user role"),
    ):
        search_policy_chunks("Show me HR policies", "super_admin")

    mock_embed.assert_not_called()


def test_empty_question_is_rejected_before_embedding():
    """An empty question must not trigger an embedding request."""

    with (
        patch("app.rag.retrieval_service.embed_query") as mock_embed,
        pytest.raises(ValueError, match="Question cannot be empty"),
    ):
        search_policy_chunks("   ", "employee")

    mock_embed.assert_not_called()


@pytest.mark.parametrize("invalid_limit", [0, -1, 21, True, 5.5])
def test_invalid_result_limit_is_rejected(invalid_limit):
    """Invalid result limits must be rejected before embedding."""

    with (
        patch("app.rag.retrieval_service.embed_query") as mock_embed,
        pytest.raises((ValueError, TypeError)),
    ):
        search_policy_chunks(
            "Show me leave policies",
            "employee",
            limit=invalid_limit,
        )

    mock_embed.assert_not_called()
