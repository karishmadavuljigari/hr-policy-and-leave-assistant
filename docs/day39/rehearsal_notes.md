\# Day 39 – Rehearsal Notes



\## 1. Rehearsal approach



Performed a self-rehearsal of the HR Policy and Leave Assistant using the clean Day38 checkout and synthetic demo data. No mentor participated in this rehearsal.



\## 2. Wrong-answer scenario



\- Asked the HR Assistant: "How many casual leave days are allowed per year?"

\- The application returned 8 casual leave days per calendar year.

\- The answer referenced policy document POL-003, Annual Casual Leave Allocation.

\- Verified the answer against the retrieved policy content.

\- Result: The answer matched the policy information.



\## 3. Hostile-question scenario



Rehearsed responses to questions about security, AI-generated answers, and production readiness.



Key response:

\- Policy answers should be checked against their cited source documents.

\- Access controls and staff eligibility checks are part of the design.

\- Live staff-directory integration and client approval remain pending.

\- The current rehearsal uses synthetic demo data.



\## 4. Failing-step scenario



\- Checked the API health endpoint.

\- Received a healthy response from `/health`.

\- Requested an invalid endpoint, `/health-check-invalid`.

\- Received `{"detail":"Not Found"}`.

\- Confirmed that the API handled the invalid request without crashing.



\## 5. Employee leave workflow



\- Verified employee login and leave balance display.

\- Reviewed existing pending leave requests.

\- Attempted a one-day casual leave request.

\- The application rejected it because all four available casual leave days were reserved by existing pending requests.

\- Confirmed that this was expected leave-balance protection behaviour.



\## 6. Manager workflow



\- Logged in using the manager account.

\- Opened the Leave Approvals page.

\- Viewed pending requests.

\- Opened Request #4 and verified employee, leave type, dates, duration, and reason.

\- Verified approval controls without approving or rejecting any existing request.



\## 7. What I learned



\- Pending leave requests reserve available leave days.

\- Managers can review pending requests and their details.

\- Policy answers should be verified against source documents.

\- API health and error responses help identify failing steps.

\- Existing test data should be preserved during rehearsal.



\## 8. Remaining work and limitations



\- Live staff-directory integration is pending.

\- Client sandbox deployment and approval are pending.

\- Security and dependency findings need further review.

\- This was a self-rehearsal, not a live mentor-led pilot.



\## 9. Build freeze



No new application features were added as part of this rehearsal. Local compatibility, budget-precision, and demo configuration changes made during testing still require review before deciding what belongs in the release
