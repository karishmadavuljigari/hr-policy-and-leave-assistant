\# Day 33 — Work Reflection



\## Plan

Instrument the HR Policy Assistant and Day 12 LangGraph agent with tracing.

Verify successful traces, compare observability tools, and define measurable service-quality indicators.



\## Note

\*\*What I did:\*\*

\- Integrated OpenTelemetry with FastAPI.

\- Ran Jaeger and captured a real HR policy request trace.

\- Added GenAI spans for Gemini embeddings and chat calls.

\- Enabled LangSmith tracing for the Day 12 LangGraph agent.

\- Captured a successful model-tool-model workflow.

\- Compared Jaeger and LangSmith.

\- Documented SLIs, alert thresholds, Langfuse architecture, and a training outline.



\*\*What I learned:\*\*

\- A trace represents an end-to-end request; spans represent individual operations.

\- Jaeger helps identify application bottlenecks.

\- LangSmith helps inspect LLM and agent workflows.

\- Groundedness needs a separate evaluation process.



\*\*What remains unclear:\*\*

\- Production alerting and dashboard integration.

\- Reliable groundedness evaluation at scale.

\- Production deployment and operation of self-hosted Langfuse.



\## Minutes blocked

\[Enter your actual approximate blocked minutes.]



\## AI use log

\*\*Tool used:\*\* ChatGPT



\*\*What I asked:\*\* Guidance for OpenTelemetry instrumentation, Jaeger setup, LangSmith tracing, troubleshooting, SLI definitions, and report preparation.



\*\*What I accepted:\*\* Step-by-step setup guidance, tracing concepts, comparison structure, and proposed SLI thresholds.



\*\*What I verified independently:\*\* FastAPI health response, successful policy request, Jaeger spans, LangSmith successful trace, 81 passing tests, and Ruff checks.



\*\*What I did not share:\*\* API keys, passwords, or confidential credentials.

