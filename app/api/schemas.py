
from datetime import date, datetime
from decimal import Decimal
from typing import Literal

from pydantic import BaseModel, Field, model_validator

# -------------------------------
# HR Policy Question Schemas
# -------------------------------

class AskRequest(BaseModel):
    """Data received when a user asks an HR policy question."""

    question: str = Field(min_length=3, max_length=1000)


class CitationResponse(BaseModel):
    """One policy source supporting an answer."""

    document_id: str
    section: str


class AskResponse(BaseModel):
    """Structured response returned by the HR assistant."""

    answer: str
    found: bool
    citations: list[CitationResponse]


# -------------------------------
# Health Check Schema
# -------------------------------

class HealthResponse(BaseModel):
    """Response returned by the API health endpoint."""

    status: str
    service: str


# -------------------------------
# Authentication Schemas
# -------------------------------

class LoginRequest(BaseModel):
    """Credentials submitted by a user during login."""

    employee_id: str = Field(min_length=1, max_length=20)
    password: str = Field(min_length=12, max_length=128)


class LoginResponse(BaseModel):
    """Authentication result returned after successful login."""

    access_token: str
    token_type: str
    employee_id: str
    full_name: str
    role: str


# -------------------------------
# Leave Balance Schema
# -------------------------------

class LeaveBalanceResponse(BaseModel):
    """Leave balance belonging to the authenticated employee."""

    leave_type: str
    total_days: Decimal
    used_days: Decimal
    available_days: Decimal


# -------------------------------
# Leave Request Schemas
# -------------------------------

class LeaveRequestCreate(BaseModel):
    """Leave request submitted by an employee."""

    leave_type: Literal["earned", "sick", "casual"]
    start_date: date
    end_date: date
    reason: str = Field(min_length=10, max_length=1000)

    @model_validator(mode="after")
    def validate_dates(self):
        if self.end_date < self.start_date:
            raise ValueError("End date cannot be before start date.")
        return self


class LeaveRequestResponse(BaseModel):
    """Leave request information returned by the API."""

    request_id: int
    employee_id: str
    manager_id: str
    leave_type: str
    start_date: date
    end_date: date
    number_of_days: Decimal
    reason: str
    status: str
    submitted_at: datetime


class LeaveRequestHistoryResponse(BaseModel):
    """Leave request history for the authenticated employee."""

    request_id: int
    employee_id: str
    manager_id: str
    leave_type: str
    start_date: date
    end_date: date
    number_of_days: Decimal
    reason: str
    status: str
    submitted_at: datetime
    decided_by: str | None = None
    decision_reason: str | None = None
    decided_at: datetime | None = None




class LeaveDecisionRequest(BaseModel):
    """Manager's decision when reviewing a leave request."""

    decision_reason: str | None = Field(
        default=None,
        max_length=1000,
    )
