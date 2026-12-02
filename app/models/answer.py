from pydantic import BaseModel, Field, field_validator, model_validator


class PolicyCitation(BaseModel):
    """Reference to the policy document supporting an answer."""

    document_id: str = Field(min_length=1)
    section: str = Field(min_length=1)

class PolicyAnswer(BaseModel):
    """Structured answer generated from authorised HR policies."""

    answer: str = Field(min_length=1)
    found: bool
    citations: list[PolicyCitation] = Field(default_factory=list)

    @field_validator("answer")
    @classmethod
    def answer_must_not_be_blank(cls, value: str) -> str:
        """Reject answers containing only whitespace."""

        if not value.strip():
            raise ValueError("Answer cannot be empty.")

        return value.strip()

    @model_validator(mode="after")
    def validate_citations(self):
        """Ensure the answer and its citations are consistent."""

        if self.found and not self.citations:
            raise ValueError(
                "An answer marked as found must include citations."
            )

        if not self.found and self.citations:
            raise ValueError(
                "An answer marked as not found cannot include citations."
            )

        return self