
import os


def _get_timeout() -> float:
    """Read and validate the staff-directory timeout."""
    try:
        timeout = float(
            os.getenv("STAFF_DIRECTORY_TIMEOUT_SECONDS", "3")
        )
    except ValueError:
        return 3.0

    if not 0.5 <= timeout <= 10:
        return 3.0

    return timeout


STAFF_DIRECTORY_ENABLED = (
    os.getenv("STAFF_DIRECTORY_ENABLED", "false").lower() == "true"
)

STAFF_DIRECTORY_URL = os.getenv(
    "STAFF_DIRECTORY_URL", ""
).strip()

STAFF_DIRECTORY_TIMEOUT_SECONDS = _get_timeout()
