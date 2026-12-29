from datetime import date, timedelta

import pytest

from app.staff_access import service
from app.staff_access.models import StaffEligibility
from app.staff_access.service import (
    StaffAccessDeniedError,
    validate_staff_eligibility,
)


def test_directory_disabled_denies_access(monkeypatch):
    monkeypatch.setattr(service, "STAFF_DIRECTORY_ENABLED", False)
    monkeypatch.setattr(service, "STAFF_DIRECTORY_DEMO_MODE", False)

    staff = StaffEligibility(
        staff_id="EMP001",
        category="employee",
        eligible=True,
    )

    with pytest.raises(StaffAccessDeniedError):
        validate_staff_eligibility(staff)


def test_eligible_employee_is_allowed(monkeypatch):
    monkeypatch.setattr(service, "STAFF_DIRECTORY_ENABLED", True)

    staff = StaffEligibility(
        staff_id="EMP001",
        category="employee",
        eligible=True,
    )

    assert validate_staff_eligibility(staff) == staff


def test_intern_is_denied(monkeypatch):
    monkeypatch.setattr(service, "STAFF_DIRECTORY_ENABLED", True)

    staff = StaffEligibility(
        staff_id="INT001",
        category="intern",
        eligible=True,
    )

    with pytest.raises(StaffAccessDeniedError):
        validate_staff_eligibility(staff)


def test_ineligible_staff_is_denied(monkeypatch):
    monkeypatch.setattr(service, "STAFF_DIRECTORY_ENABLED", True)

    staff = StaffEligibility(
        staff_id="EMP002",
        category="employee",
        eligible=False,
    )

    with pytest.raises(StaffAccessDeniedError):
        validate_staff_eligibility(staff)


def test_contractor_expiry_date_is_inclusive(monkeypatch):
    monkeypatch.setattr(service, "STAFF_DIRECTORY_ENABLED", True)

    staff = StaffEligibility(
        staff_id="CON001",
        category="contractor",
        eligible=True,
        expires_on=date.today(),
    )

    assert validate_staff_eligibility(staff) == staff


def test_expired_contractor_is_denied(monkeypatch):
    monkeypatch.setattr(service, "STAFF_DIRECTORY_ENABLED", True)

    staff = StaffEligibility(
        staff_id="CON002",
        category="contractor",
        eligible=True,
        expires_on=date.today() - timedelta(days=1),
    )

    with pytest.raises(StaffAccessDeniedError):
        validate_staff_eligibility(staff)