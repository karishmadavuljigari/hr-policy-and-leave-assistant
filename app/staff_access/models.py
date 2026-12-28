from datetime import date
from typing import Literal

from pydantic import BaseModel


class StaffEligibility(BaseModel):
    staff_id: str
    category: Literal["employee", "contractor", "intern"]
    eligible: bool
    expires_on: date | None = None