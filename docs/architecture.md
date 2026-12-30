# HR Policy and Leave Assistant — Final High-Level Design

**Version:** Day 38 handover draft  
**Date:** 30 December 2026  
**Status:** Local pilot implementation; client integrations and approvals remain pending where stated.

## 1. Purpose

The HR Policy and Leave Assistant provides employees, managers and HR administrators with role-aware policy answers and leave-management workflows.

The application combines deterministic backend controls, permission-aware retrieval, Gemini language models and workflow automation.

The Day36 C2 addition introduces staff eligibility checks and message screening before chatbot messages reach retrieval or LLM processing.

## 2. Architecture overview

The main components are:

- Streamlit: User interface.
- FastAPI: Backend API and security enforcement.
- Authentication: Login, JWT verification and application-role authorization.
- Staff access: Eligibility verification for the C2 pilot.
- Message screening: Detects supported customer-sensitive information.
- PostgreSQL and pgvector: Stores application data, policy content, embeddings and leave records.
- Gemini: Embedding and answer generation.
- n8n: Receives leave-request notifications.

## 3. Architecture diagram

```mermaid
flowchart TB
    USER[Employee / Manager / HR Admin]
    UI[Streamlit Interface]
    API[FastAPI Application]

    AUTH[Authentication and Role Authorization]
    ELIG[Staff Eligibility Check]
    SCREEN[Message Screening]

    POLICY[Policy API]
    AGENT[AI Agent]
    LEAVE[Leave Management API]

    RET[Permission-Aware Retrieval]
    EMB[Gemini Embedding Model]
    LLM[Gemini Generation Model]

    DB[(PostgreSQL + pgvector)]

    WEBHOOK[n8n Webhook]
    WF[n8n Notification Workflow]
    MGR[Manager Pending Leave Queue]

    USER --> UI
    UI --> API
    API --> AUTH
    AUTH --> ELIG
    ELIG -->|Eligible| SCREEN
    ELIG -->|Unknown / ineligible / unavailable| DENY[DENY]
    SCREEN -->|Sensitive data detected| BLOCK[BLOCK]
    SCREEN -->|Passed| POLICY
    SCREEN -->|Passed| AGENT
    AUTH --> LEAVE

    POLICY --> RET
    AGENT --> RET
    RET --> EMB
    EMB --> DB
    RET --> LLM
    LLM --> POLICY
    LLM --> AGENT

    RET --> DB
    LEAVE --> DB
    AUTH --> DB

    LEAVE -->|Successful submission| WEBHOOK
    WEBHOOK --> WF
    WF --> MGR
    MGR --> DB
```

## 4. Main components

| Component | Responsibility |
|---|---|
| Streamlit | Employee, manager and HR user interface |
| FastAPI | Request handling and backend enforcement |
| Authentication | Login and JWT verification |
| Role authorization | Enforces employee, manager and HR admin permissions |
| Staff eligibility | Checks whether staff are permitted to use the chatbot |
| Message screening | Detects supported sensitive information before downstream processing |
| PostgreSQL + pgvector | Stores users, policies, embeddings, leave data and audit records |
| Gemini Embedding | Converts questions into vector embeddings |
| RAG retrieval | Retrieves permitted policy chunks |
| Gemini Generation | Generates answers grounded in retrieved content |
| AI Agent | Uses validated leave-balance and leave-request tools |
| n8n | Processes leave-submission notification events |

## 5. Staff eligibility and message-screening controls

### Eligibility rules

The C2 pilot defines these proposed rules:

- Employees: Allow when the authoritative directory confirms eligibility.
- Contractors: Allow through the confirmed expiry date, inclusive.
- Interns: Deny during the pilot.
- Unknown or unauthorized staff: Deny by default.
- Directory unavailable: Fail closed and deny access.

Application roles remain separate from staff categories:

- employee
- manager
- hr_admin

A staff category must not replace an application authorization role.

### Message screening

Current implemented detection categories:

- Email addresses.
- Phone numbers.
- Luhn-valid payment-card numbers.

If supported sensitive information is detected, the request is blocked before retrieval or LLM processing.

The current implementation does not claim detection of customer names, physical addresses or contract identifiers.

### Integration status

The local eligibility and screening implementation is present in the application.

Live client staff-directory integration, client API credentials and final client approval remain pending.

The current local pilot configuration must not be represented as a completed production directory integration.

## 6. Policy-question flow

1. User submits a question through Streamlit.
2. FastAPI verifies authentication.
3. Staff eligibility is checked.
4. Message screening runs before downstream processing.
5. Application-role authorization is enforced.
6. Restricted topics are checked.
7. Retrieval searches permitted policy chunks in PostgreSQL.
8. Gemini generates an answer using retrieved policy information.
9. The answer and citations are returned to the user.

## 7. Leave-request flow

1. Employee asks the assistant to apply for leave.
2. The backend uses the authenticated employee identity.
3. Leave balance, dates and policy rules are validated.
4. The leave request is saved as pending manager review.
5. A notification event is sent to n8n.
6. The manager reviews the request through the manager queue.
7. Approval or rejection updates the request and audit record.

The AI agent does not approve or reject leave requests. Human approval remains mandatory.

## 8. Data and security controls

- Authentication is required for protected endpoints.
- Employee identity comes from verified authentication context.
- Application roles control access to protected functions.
- Staff eligibility is checked independently of application roles.
- Directory errors must not grant chatbot access.
- Message screening occurs before retrieval and LLM processing.
- Blocked original messages and detected sensitive values must not be stored in security logs.
- Retrieval permissions are enforced before policy content reaches the LLM.
- Restricted topics are handled by backend controls.
- Leave submissions and decisions are recorded.
- Webhook notifications use a shared secret.
- Credentials and environment secrets are excluded from Git.

## 9. Deployment architecture

The application uses:

- FastAPI backend on port 8000 locally.
- Streamlit interface on port 8501.
- PostgreSQL with pgvector on host port 5436.
- n8n on host port 5679.
- Gemini API for embeddings and generation.

Docker Compose is used for local multi-service execution.

Production deployment requires approved hosting, secret management, monitoring, client directory integration and client security approval.

## 10. Automation limitation

The current n8n workflow receives the leave-request webhook and structures notification data.

It does not currently send an external email or push notification. Managers access pending requests through the application's manager queue.

## 11. Known limitations

1. Live client staff-directory integration is pending.
2. Client approval of the C2 pilot is pending.
3. Message screening does not yet cover customer names, physical addresses or contract identifiers.
4. The n8n workflow does not send external email or push notifications.
5. Local pilot configuration is not proof of production readiness.
6. The Pillow dependency vulnerability CVE-2026-137940 remains open for monitoring and remediation.
7. Bandit reported a Medium webhook URL handling finding that requires review.
8. Production deployment, monitoring and client acceptance remain separate activities.

## 12. Rollback principles

- Disable the C2 chatbot access integration using an approved configuration switch.
- Keep access denied if staff eligibility cannot be verified.
- Restore the previously approved application version if required.
- Verify health checks and critical application workflows after rollback.
- Record the rollback and obtain client approval before re-enabling the pilot.

Detailed rollback commands and verification steps are maintained in the Day38 runbook.

## 13. Architecture design principle

The language model assists with understanding and answering questions.

Authentication, staff eligibility, message screening, authorization, database access, leave validation and approval decisions remain controlled by deterministic backend application logic.

Human approval remains mandatory for leave decisions.