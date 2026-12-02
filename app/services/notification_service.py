
"""Send leave-request notifications to the n8n workflow."""

import json
import logging
import os
from urllib.error import URLError
from urllib.request import Request, urlopen

from dotenv import load_dotenv

load_dotenv()

logger = logging.getLogger(__name__)


def send_manager_notification(leave_request: dict) -> bool:
    """Notify n8n after a leave request has been saved."""

    webhook_url = os.getenv("N8N_WEBHOOK_URL")
    webhook_secret = os.getenv("N8N_WEBHOOK_SECRET")

    if not webhook_url or not webhook_secret:
        logger.warning("n8n notification settings are missing.")
        return False

    payload = {
        "request_id": leave_request["request_id"],
        "employee_id": leave_request["employee_id"],
        "manager_id": leave_request["manager_id"],
        "leave_type": leave_request["leave_type"],
        "start_date": str(leave_request["start_date"]),
        "end_date": str(leave_request["end_date"]),
        "number_of_days": str(leave_request["number_of_days"]),
        "status": leave_request["status"],
    }

    request = Request(
        webhook_url,
        data=json.dumps(payload).encode("utf-8"),
        headers={
            "Content-Type": "application/json",
            "X-HR-Webhook-Secret": webhook_secret,
        },
        method="POST",
    )

    try:
        with urlopen(request, timeout=5) as response:
            if 200 <= response.status < 300:
                logger.info(
                    "Manager notification sent for leave request %s.",
                    leave_request["request_id"],
                )
                return True

            logger.warning("n8n returned HTTP status %s.", response.status)
            return False

    except (URLError, TimeoutError, OSError) as exc:
        logger.warning("Could not send n8n manager notification: %s", exc)
        return False
