
import pytest
from pydantic import ValidationError

from app.models.answer import PolicyAnswer


def test_valid_answer_with_citation():
    """A supported policy answer with a citation should be accepted."""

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

    assert answer.found is True
    assert len(answer.citations) == 1
    assert answer.citations[0].document_id == "POL-001"


def test_found_answer_without_citation_is_rejected():
    """A supported answer must include at least one citation."""

    with pytest.raises(ValidationError, match="must include citations"):
        PolicyAnswer(
            answer="Employees receive 20 earned leave days.",
            found=True,
            citations=[],
        )


def test_not_found_answer_without_citation_is_accepted():
    """An unsupported question should have no citations."""

    answer = PolicyAnswer(
        answer="I could not find this information in the available HR policies.",
        found=False,
    )

    assert answer.found is False
    assert answer.citations == []


def test_not_found_answer_with_citation_is_rejected():
    """An unsupported answer must not contain policy citations."""

    with pytest.raises(
        ValidationError,
        match="cannot include citations",
    ):
        PolicyAnswer(
            answer="I could not find this information.",
            found=False,
            citations=[
                {
                    "document_id": "POL-001",
                    "section": "Annual Leave Allocation",
                }
            ],
        )


def test_blank_answer_is_rejected():
    """An answer containing only whitespace must be rejected."""

    with pytest.raises(ValidationError, match="Answer cannot be empty"):
        PolicyAnswer(
            answer="   ",
            found=False,
        )
