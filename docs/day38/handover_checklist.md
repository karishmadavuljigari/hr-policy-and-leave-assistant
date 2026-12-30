\# Day 38 — Handover Checklist



\*\*Project:\*\* HR Policy and Leave Assistant  

\*\*Date:\*\* 30 December 2026  

\*\*Branch:\*\* day38-handover



\## 1. Application and repository



\- \[ ] Confirm the correct repository and branch.

\- \[ ] Review all modified and untracked files before staging.

\- \[ ] Confirm the application starts using the documented commands.

\- \[ ] Confirm FastAPI health check.

\- \[ ] Confirm Streamlit interface responds.

\- \[ ] Confirm PostgreSQL connectivity.

\- \[ ] Confirm n8n availability.



\## 2. Security and access



\- \[ ] Review authentication and application-role authorization.

\- \[ ] Confirm employee identity is taken from authenticated context.

\- \[ ] Review staff eligibility rules.

\- \[ ] Confirm unknown and ineligible staff are denied.

\- \[ ] Confirm directory failures fail closed.

\- \[ ] Review supported message-screening categories.

\- \[ ] Confirm blocked messages do not reach retrieval or LLM processing.

\- \[ ] Review outstanding security scan findings.

\- \[ ] Confirm secrets are not committed to Git.



\## 3. Functional verification



\- \[ ] Test policy question and policy citations.

\- \[ ] Test leave-balance retrieval.

\- \[ ] Test leave-request validation and submission.

\- \[ ] Confirm manager approval remains a human action.

\- \[ ] Confirm notification webhook behavior.

\- \[ ] Confirm manager queue behavior.



\## 4. Documentation



\- \[ ] High-level design: docs/architecture.md

\- \[ ] Day38 app-scan workbook.

\- \[ ] Day38 runbook.

\- \[ ] Known limitations and rollback steps.

\- \[ ] Reuse note.

\- \[ ] Clean-checkout log.

\- \[ ] Executive readout draft.



\## 5. Release readiness



\- \[ ] Run the full test suite.

\- \[ ] Run Ruff.

\- \[ ] Run the required security scans.

\- \[ ] Resolve or document outstanding findings.

\- \[ ] Verify documented commands in a clean checkout.

\- \[ ] Review release notes.

\- \[ ] Create an annotated Git release tag after approval.

\- \[ ] Verify GitHub release information.



\## 6. Outstanding dependencies



\- Client staff-directory API integration and credentials.

\- Client confirmation of staff categories and eligibility rules.

\- Client approval of the C2 pilot.

\- Additional sensitive-data detection categories.

\- Production deployment and operational approval.



\## 7. Handover acceptance



\*\*Current status:\*\* Documentation and local pilot handover in progress.



Do not describe the solution as production-ready until the outstanding client integrations, approvals, deployment checks and security reviews are complete.

