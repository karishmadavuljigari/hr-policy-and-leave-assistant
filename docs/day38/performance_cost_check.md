\# Day 38 — Performance and Cost Check



\## Scope



This is a preliminary code and local-environment review. No production load test or cloud cost measurement was performed.



\## Performance Checks



| Area | Check / Observation | Status |

|---|---|---|

| Automated tests | Clean checkout: 115 passed, 1 warning | Pass |

| Static analysis | Ruff: all checks passed | Pass |

| Database | PostgreSQL container became healthy | Pass |

| API | `/health` returned HTTP 200 with healthy status | Pass |

| n8n | `/healthz` returned HTTP 200 | Pass |

| Streamlit | Clean checkout launched separately; HTTP 200 | Basic check only |

| Database indexes | No benchmark or index effectiveness measurement completed | Not measured |

| Query bounds | No systematic review of all database queries completed | Not measured |

| Timeouts | Existing webhook call uses a 5-second timeout; other paths need review | Partial |

| Load and concurrency | No production-like load test completed | Not measured |



\## Security and Dependency Observations



\- Bandit reported no High findings in the clean checkout.

\- One Medium B310 finding remains at the webhook `urlopen` call.

\- One Low B105 finding relates to the standard bearer token type.

\- pip-audit reported Pillow 13.0.0 with CVE-2026-137940. The scan did not provide a verified fixed version.

\- The course `/app-scan` was not verified or executed.



\## Cost Observations



\- The clean-checkout exercise used local Docker containers and local development resources.

\- No cloud hosting, managed database, LLM usage, or production monitoring bill was measured.

\- No reliable monthly production cost can be stated without expected user volume, request volume, hosting region, model usage, retention requirements, and availability targets.

\- Potential cost drivers include API hosting, PostgreSQL storage and compute, LLM tokens, monitoring/log retention, backups, and support.



\## Recommended Follow-up



1\. Review database indexes against actual query patterns and use query plans before adding indexes.

2\. Check database queries for pagination, result limits, and unbounded retrieval.

3\. Review timeout and retry behavior for external services.

4\. Run representative load tests in an approved environment and record latency, throughput, and resource use.

5\. Estimate monthly cost using an agreed pilot workload and actual provider pricing.

6\. Re-run dependency and security scans after any approved remediation.



\## Conclusion



The local clean-checkout checks provide useful evidence that the documented application can be installed and started. Performance, scalability, production cost, and cloud readiness remain unmeasured and require a controlled pilot assessment.

