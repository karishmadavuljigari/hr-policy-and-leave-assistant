from datetime import date

from app.staff_access.config import STAFF_DIRECTORY_ENABLED
from app.staff_access.models import StaffEligibility


class StaffAccessDeniedError(Exception):
    """Raised when staff eligibility cannot be confirmed."""



def validate_staff_eligibility(
    staff: StaffEligibility | None,
) -> StaffEligibility:
    """Apply the pilot's staff eligibility rules."""

    if not STAFF_DIRECTORY_ENABLED:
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