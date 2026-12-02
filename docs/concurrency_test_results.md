\# Leave Approval Concurrency Test Results



\## Objective



Verify that two simultaneous manager approval attempts for the same pending leave request cannot cause duplicate approval or duplicate leave-balance deduction.



\## Test setup



\- Employee: EMP001

\- Assigned manager: MGR001

\- Leave type: Earned leave

\- Request ID: 3

\- Requested period: 21–22 December 2026

\- Requested working days: 2

\- Initial earned leave balance before this test: 18 days



\## Execution



Two concurrent HTTP POST requests were sent to:



`/leave/requests/3/decision?decision=approve`



Both requests used the assigned manager's authentication token.



\## Results



| Attempt | HTTP status | Result |

|---|---:|---|

| First | 400 | Rejected because the request was no longer pending |

| Second | 200 | Approval succeeded |



\## Database verification



\- Request 3 status: APPROVED

\- Deciding manager: MGR001

\- Earned leave used before test: 2 days

\- Earned leave used after test: 4 days

\- Additional deduction: Exactly 2 days

\- Approval audit events for request 3: Exactly 1



\## Conclusion



The controlled simultaneous approval test passed. Only one approval succeeded, the leave balance was deducted once, and the decision was recorded in the audit log.



The implementation uses a consistent balance-first, request-second row-locking order and performs the balance update, request decision, and audit insertion within one database transaction.



This test demonstrates the tested concurrency scenario; it does not establish proof against every possible production concurrency condition.
