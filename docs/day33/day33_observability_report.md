\# Day 33 — Observability Report



\## 1. Tracing implementation



\### Jaeger — FastAPI HR Policy Assistant

OpenTelemetry tracing was integrated into the FastAPI application.



A policy-question request produced a trace containing:

\- HTTP request handling

\- Gemini query embedding

\- PostgreSQL policy retrieval

\- Gemini chat completion



\*\*Observed trace:\*\* HTTP 200, total duration 7.0 seconds.



| Operation | Observed duration |

|---|---:|

| Gemini embedding | 2.4 s |

| PostgreSQL retrieval | 156 ms |

| Gemini chat | 4.4 s |

| Complete request | 7.0 s |



The LLM call was the slowest observed operation. Prompt and response content were not recorded.



\### LangSmith — Day 12 LangGraph Agent

LangSmith tracing successfully captured a synthetic ticket workflow:



`User request → model → ticket\_lookup tool → model → final answer`



\- Trace status: Success

\- Duration: 0.53 seconds

\- Tool: `ticket\_lookup`

\- Test ticket: `T-100`



Synthetic data was used for this demonstration.



\## 2. Jaeger vs LangSmith



| Area | Jaeger | LangSmith |

|---|---|---|

| Main purpose | Distributed application tracing | LLM and agent tracing |

| Observes | HTTP, database, embedding and model spans | Agent runs, model calls and tools |

| Strength | Service-level performance diagnosis | Agent workflow inspection |

| Used in | HR Policy Assistant | Day 12 LangGraph agent |



\*\*Conclusion:\*\* Jaeger provides visibility across application infrastructure. LangSmith provides deeper visibility into LLM and agent execution. They complement each other.



\## 3. Service Level Indicators (SLIs)



These are proposed initial lab alert thresholds, not measured production results.



| SLI | Measurement | Proposed alert threshold |

|---|---|---|

| Latency | Percentage of requests completing within the target; monitor p95 | p95 greater than 10 seconds |

| Error rate | Failed requests divided by total requests | Greater than 2% over 5 minutes |

| Groundedness failures | Answers failing citation or evidence checks divided by evaluated answers | Greater than 5% over an evaluation batch |



Groundedness requires a separate evaluation process. OpenTelemetry tracing alone cannot determine whether an answer is factually grounded.



\## 4. Langfuse overview



Langfuse is an open-source LLM observability platform that can be self-hosted.



It supports:

\- LLM traces and observations

\- Prompt and response monitoring

\- Token usage and cost tracking

\- Evaluation and feedback



A typical self-hosted deployment requires PostgreSQL, ClickHouse, Redis and blob storage. This is relatively heavy for a laptop-based lab, so Jaeger and LangSmith were selected for this exercise.



\## 5. Dashboard and evidence



The trace screenshots are stored in `docs/day33/`:



\- `jaeger\_policy\_trace.png`

\- `langsmith\_agent\_trace.png`



The Jaeger trace recorded a 7.0-second request, with Gemini chat taking 4.4 seconds. The LangSmith synthetic agent trace completed successfully in 0.53 seconds.



\## 6. Training pack outline



\*\*Audience\*\*

\- Employees

\- Managers

\- HR administrators

\- IT and support teams



\*\*User needs\*\*

\- Understand how to ask HR policy questions.

\- Learn how to interpret policy citations.

\- Understand when to escalate unanswered questions.

\- Learn how support teams monitor service health.



\*\*Format\*\*

\- Short instructor-led demonstration

\- Guided hands-on exercises

\- Quick-reference guide

\- Question-and-answer session



\*\*Suggested duration:\*\* 60 minutes

\- 10 minutes: Introduction and access

\- 20 minutes: Employee and manager workflows

\- 15 minutes: Citations, privacy and escalation

\- 10 minutes: Monitoring and support overview

\- 5 minutes: Questions



\## 7. Key learning



OpenTelemetry provides vendor-neutral instrumentation. Jaeger visualizes distributed traces, while LangSmith helps inspect agent execution. SLIs translate observability data into measurable service-quality objectives. Groundedness must be evaluated separately.





