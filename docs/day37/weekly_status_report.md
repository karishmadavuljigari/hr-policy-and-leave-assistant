# Weekly Status Report - HR Policy and Leave Assistant



**Date:** 29 December 2026

**Status:** Synthetic pilot validation in progress



## 1. Done



- Verified PostgreSQL, n8n and FastAPI were running.

- Verified Streamlit UI returned HTTP 200.

- Signed in using synthetic employee EMP001.

- Successfully tested a casual leave policy question.

- Confirmed the answer included POL-003 citations.

- Re-ran staff-access, message-screening and API-security tests.

- All 16 focused security tests passed.

- Full test suite previously reported 126 passed.

- Ruff checks passed.



## 2. Next



- Complete additional pilot scenarios using synthetic data.

- Review mentor feedback when received.

- Complete the late change-request assessment.

- Run final tests and security scans.

- Prepare pull request and hand-in evidence.



## 3. Risks



- Staff directory is currently a local synthetic demo, not a live client directory.

- Message screening currently detects email, phone and payment-card patterns.

- Customer names, physical addresses and contract IDs are not yet covered.

- OpenTelemetry dependency produces a deprecation warning.

- No mentor feedback or late change request has been received.



## 4. Decisions Needed



- Client confirmation of staff-directory integration.

- Confirmation of additional sensitive-data detection requirements.

- Decision on any late change request.

- Confirmation of pilot acceptance criteria.



## Overall Status



The synthetic pilot environment is operational.

Initial policy and security checks passed.

Production readiness and client acceptance have not yet been established.

