
import os
from concurrent.futures import ThreadPoolExecutor
from threading import Barrier

import httpx

API_URL = "http://127.0.0.1:8000"
REQUEST_ID = int(os.getenv("LEAVE_REQUEST_ID", "0"))

if REQUEST_ID <= 0:
    raise RuntimeError("Set LEAVE_REQUEST_ID to a valid pending request ID.")

manager_token = os.getenv("MANAGER_TOKEN")

if not manager_token:
    raise RuntimeError("MANAGER_TOKEN is not set in this CMD window.")

headers = {
    "Authorization": f"Bearer {manager_token}",
}

# Make both threads wait until they are ready to send.
start_together = Barrier(2)


def approve_request(attempt_number):
    start_together.wait()

    response = httpx.post(
        f"{API_URL}/leave/requests/{REQUEST_ID}/decision",
        params={"decision": "approve"},
        json={"decision_reason": None},
        headers=headers,
        timeout=30,
    )

    try:
        response_body = response.json()
    except ValueError:
        response_body = response.text

    return {
        "attempt": attempt_number,
        "status_code": response.status_code,
        "response": response_body,
    }


print(f"Sending two simultaneous approvals for request {REQUEST_ID}...")

with ThreadPoolExecutor(max_workers=2) as executor:
    futures = [
        executor.submit(approve_request, 1),
        executor.submit(approve_request, 2),
    ]

    results = [future.result() for future in futures]

for result in results:
    print(f"\nAttempt {result['attempt']}")
    print(f"HTTP status: {result['status_code']}")
    print(f"Response: {result['response']}")

status_codes = sorted(result["status_code"] for result in results)

if status_codes == [200, 400]:
    print("\nPASS: Only one approval succeeded.")
else:
    print("\nREVIEW: The results differ from the expected 200 and 400.")
