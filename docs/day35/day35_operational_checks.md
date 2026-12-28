\# Day 35 - Operational Checks



Date: 28 December 2026



\## Application health

\- FastAPI health endpoint: HTTP 200.

\- PostgreSQL: Running and healthy.

\- n8n: Running.

\- Jaeger: Running.

\- Jaeger API traces: Verified.



\## Cost controls

\- Daily budget configuration: USD 1.00.

\- Fallback model: gemini-3.1-flash-lite.

\- Global kill switch: false (disabled).

\- Budget reservation and settlement: Implemented.

\- Token and request-cost accounting: Implemented.

\- Budget exhaustion blocking: Covered by Day 34 tests.



\## Logging and alerting

\- OpenTelemetry tracing: Verified in Jaeger.

\- Cost tracking: Implemented.

\- Dedicated budget alert implementation: Not verified.

\- Alert delivery: Not verified.



\## Recovery

\- PostgreSQL backup: Created and validated.

\- Restore into isolated test database: PASS.

\- Git rollback rehearsal: PASS.



\## Overall

Local operational checks completed.

Budget enforcement and tracing verified.

Budget alerting and production deployment remain

items to address before a live production pilot.



\## Budget warning logs



Application warning logs are implemented for both primary and fallback

LLM budget exhaustion paths.



Primary budget exhaustion: logger.warning verified.

Fallback budget exhaustion: logger.warning verified.



Gateway tests: 8 passed.

Full test suite: 110 passed.

Ruff: All checks passed.



Limitation: Application warning logs are not the same as external

alert notifications. Email, SMS, or monitoring alert delivery

has not been configured or verified.

