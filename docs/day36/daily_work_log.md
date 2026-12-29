\# Day 36 – Daily Work Note and AI Use Log



\## Plan



\*\*First:\*\* Build a C2 Staff Chat Access skeleton with staff eligibility checks and customer-sensitive message screening.



\*\*Success criteria:\*\* Relevant security tests pass, the complete project test suite passes, code quality checks pass, and the implementation is committed to Git.



\## What I did



\- Reviewed the C2 Staff Chat Access pilot requirements.

\- Recorded staff eligibility, role separation and fail-closed design decisions.

\- Created staff access models, configuration and validation service.

\- Implemented message screening for email addresses, phone numbers and payment card numbers.

\- Integrated eligibility checks and message screening into the agent and policy API endpoints.

\- Created the pilot brief and technical design.

\- Prepared the client kickoff note.

\- Added Day 36 security and screening tests.

\- Ran the full test suite: 126 passed, 1 dependency deprecation warning.

\- Ran Ruff: all checks passed.

\- Committed the Day 36 implementation as `bd3839c`.



\## What I learned



\- Staff authentication and chatbot eligibility are separate checks.

\- Existing application roles should remain separate from staff categories.

\- Eligibility must be verified before processing chatbot messages.

\- Sensitive-data screening must happen before retrieval or LLM processing.

\- A fail-closed approach prevents unverified staff from accessing the chatbot.

\- Passing local tests does not mean the application is deployed to a sandbox.



\## What is still unclear



\- Client staff directory API, authentication and response contract.

\- Formal client approval of pilot scope and success metrics.

\- Additional detection rules for customer names, addresses and contract identifiers.

\- Sandbox deployment and CI verification.

\- Formal mentor sign-off on the pilot brief.



\## Minutes blocked



\[Enter actual minutes blocked. Do not estimate.]



\## AI Use Log



\*\*Tool:\*\* ChatGPT



\*\*Purpose:\*\* Understand C2 requirements, review the existing HR assistant architecture, plan the implementation, write tests and prepare pilot documentation.



\*\*Prompts/tasks used:\*\*

\- Explain the C2 pilot requirements before implementation.

\- Help define staff eligibility and fail-closed behavior.

\- Review where message screening should happen in the API.

\- Help create implementation and test steps.

\- Review Git changes and protect existing uncommitted work.

\- Help prepare the pilot brief and kickoff note.



\*\*Accepted:\*\*

\- Separate staff categories from existing application roles.

\- Deny access when eligibility cannot be verified.

\- Screen messages before retrieval and LLM processing.

\- Use synthetic test data and metadata-only security logging.



\*\*Rejected or deferred:\*\*

\- Do not invent a client directory API or credentials.

\- Do not claim that the local skeleton is a live deployment.

\- Defer unimplemented sensitive-data categories until detection rules are agreed.



\*\*Verification:\*\*

\- Reviewed source-code changes.

\- Ran 16 Day 36 targeted tests.

\- Ran 126 complete project tests.

\- Ran Ruff successfully.

\- Reviewed staged Git changes and verified commit `bd3839c`.



\## Current outcome



Local Day 36 skeleton implemented, tested and committed.



Client directory integration, formal pilot sign-off and sandbox deployment remain pending.

### Docker sandbox deployment evidence

- Built the FastAPI Docker image successfully using Python 3.12.
- Started the API container using Docker Compose.
- API health check passed at `http://127.0.0.1:8001/health`.
- PostgreSQL connection from the API container verified successfully.
- n8n container confirmed running.
- Jaeger connectivity verified successfully.
- Jaeger UI displays the `hr-policy-assistant` service.
- Final container status: API running, PostgreSQL healthy, n8n running.

**Deployment scope:** Local Docker sandbox. This is not a client production deployment.

**Remaining limitations:** Client staff directory integration, expanded sensitive-data detection, client approval and formal sign-off remain pending.
