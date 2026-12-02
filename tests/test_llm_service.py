from types import SimpleNamespace
from unittest.mock import patch

import pytest

from app.models.answer import PolicyAnswer
from app.services.llm_service import (
    answer_policy_question,
    build_generation_prompt,
    generate_structured_response,
    validate_answer_citations,
)


def test_prompt_contains_question_and_policy_source():
    """The prompt should contain the question and retrieved policy."""

    chunks = [
        {
            "document_id": "POL-001",
            "section": "Annual Leave Allocation",
            "content": "Employees receive 20 earned leave days annually.",
        }
    ]

    prompt = build_generation_prompt(
        "How many earned leave days do employees receive?",
        chunks,
    )

    assert "How many earned leave days do employees receive?" in prompt
    assert "Employees receive 20 earned leave days annually." in prompt
    assert "POL-001" in prompt
    assert "Annual Leave Allocation" in prompt
    assert "Do not invent HR policies" in prompt

def test_valid_citation_is_accepted():
    """A citation matching a retrieved source should be accepted."""

    chunks = [
        {
            "document_id": "POL-001",
            "section": "Annual Leave Allocation",
            "content": "Employees receive 20 earned leave days.",
        }
    ]

    answer = PolicyAnswer(
        answer="Employees receive 20 earned leave days.",
        found=True,
        citations=[
            {
                "document_id": "POL-001",
                "section": "Annual Leave Allocation",
            }
        ],
    )

    result = validate_answer_citations(answer, chunks)

    assert result == answer


def test_invented_citation_is_rejected():
    """A citation not present in retrieved sources must be rejected."""

    chunks = [
        {
            "document_id": "POL-001",
            "section": "Annual Leave Allocation",
            "content": "Employees receive 20 earned leave days.",
        }
    ]

    answer = PolicyAnswer(
        answer="Employees receive 30 days.",
        found=True,
        citations=[
            {
                "document_id": "POL-999",
                "section": "Special Leave Rules",
            }
        ],
    )

    with pytest.raises(ValueError, match="not present"):
        validate_answer_citations(answer, chunks)

def test_no_policy_chunks_returns_not_found():
    """No retrieved policies should produce a safe not-found response."""

    result = answer_policy_question(
        "What is the company's international relocation policy?",
        [],
    )

    assert result.found is False
    assert result.citations == []
    assert "could not find" in result.answer.lower()


@patch("app.services.llm_service.generate_structured_response")
def test_answer_policy_question_returns_valid_answer(mock_generate):
    """A valid Gemini answer with a real citation should be returned."""

    chunks = [
        {
            "document_id": "POL-001",
            "section": "Annual Leave Allocation",
            "content": "Employees receive 20 earned leave days annually.",
        }
    ]

    expected_answer = PolicyAnswer(
        answer="Employees receive 20 earned leave days annually.",
        found=True,
        citations=[
            {
                "document_id": "POL-001",
                "section": "Annual Leave Allocation",
            }
        ],
    )

    mock_generate.return_value = expected_answer

    result = answer_policy_question(
        "How many earned leave days do employees receive?",
        chunks,
    )

    assert result == expected_answer
    mock_generate.assert_called_once()


@patch("app.services.llm_service.generate_structured_response")
def test_answer_policy_question_rejects_invented_citation(mock_generate):
    """The complete answer flow must reject invented citations."""

    chunks = [
        {
            "document_id": "POL-001",
            "section": "Annual Leave Allocation",
            "content": "Employees receive 20 earned leave days annually.",
        }
    ]

    mock_generate.return_value = PolicyAnswer(
        answer="Employees receive 30 earned leave days.",
        found=True,
        citations=[
            {
                "document_id": "POL-999",
                "section": "Special Leave Rules",
            }
        ],
    )

    with pytest.raises(ValueError, match="not present"):
        answer_policy_question(
            "How many earned leave days do employees receive?",
            chunks,
        )



@patch("app.services.llm_service.get_gemini_client")
def test_invalid_gemini_response_gets_one_repair_attempt(mock_get_client):
    """An invalid first response should trigger exactly one retry."""

    invalid_response = SimpleNamespace(
        text='{"answer": "20 days", "found": true, "citations": []}'
    )

    valid_response = SimpleNamespace(
        text=(
            '{"answer": "Employees receive 20 earned leave days.", '
            '"found": true, '
            '"citations": [{"document_id": "POL-001", '
            '"section": "Annual Leave Allocation"}]}'
        )
    )

    mock_client = mock_get_client.return_value
    mock_client.models.generate_content.side_effect = [
        invalid_response,
        valid_response,
    ]

    result = generate_structured_response(
        "Answer the HR policy question."
    )

    assert result.found is True
    assert result.citations[0].document_id == "POL-001"
    assert mock_client.models.generate_content.call_count == 2
