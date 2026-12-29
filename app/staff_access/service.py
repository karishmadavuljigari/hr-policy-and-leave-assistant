from datetime import date

from app.staff_access.config import (
    STAFF_DIRECTORY_DEMO_MODE,
    STAFF_DIRECTORY_ENABLED,
)
from app.staff_access.models import StaffEligibility


class StaffAccessDeniedError(Exception):
    """Raised when staff eligibility cannot be confirmed."""

DEMO_STAFF_DIRECTORY = {
    "EMP001": StaffEligibility(
        staff_id="EMP001",
        category="employee",
        eligible=True,
    ),
}


def get_staff_eligibility(staff_id: str) -> StaffEligibility | None:
    """Look up synthetic staff records in demo mode only."""

    if not STAFF_DIRECTORY_DEMO_MODE:
        return None

    return DEMO_STAFF_DIRECTORY.get(staff_id)

def validate_staff_eligibility(
    staff: StaffEligibility | None,
) -> StaffEligibility:
    """Apply the pilot's staff eligibility rules."""

    if not STAFF_DIRECTORY_ENABLED and not STAFF_DIRECTORY_DEMO_MODE:
        raise StaffAccessDeniedError(
            "Staff eligibility cannot currently be verified."
        )

    if staff is None:
        raise StaffAccessDeniedError(
            "Staff eligibility could not be verified."
        )

    if not staff.eligible:
        raise StaffAccessDeniedError(
            "You are not currently eligible to use the chatbot."
        )

    if staff.category == "intern":
        raise StaffAccessDeniedError(
            "You are not currently eligible to use the chatbot."
        )

    if staff.category == "contractor" and (
        staff.expires_on is None or date.today() > staff.expires_on
    ):
        raise StaffAccessDeniedError(
            "Your chatbot access has expired."
        )

    return staff