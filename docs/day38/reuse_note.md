\# Day 38 — Reuse Note



\*\*Project:\*\* HR Policy and Leave Assistant  

\*\*Date:\*\* 30 December 2026  

\*\*Branch:\*\* day38-handover



\## 1. Purpose



Identify reusable code, tests, documentation and delivery practices from this project that can accelerate the next customer implementation.



Reuse must not include customer-specific data, credentials or confidential information.



\## 2. Reusable application code



| Asset | Location | Potential reuse |

|---|---|---|

| FastAPI application structure | `app/` | API routing and backend organization |

| Authentication and authorization | `app/` authentication and security modules | JWT verification and role-based access patterns |

| Policy retrieval | `app/rag/` | Permission-aware RAG retrieval patterns |

| Agent implementation | `app/agent/` | Controlled AI agent and tool patterns |

| Leave validation | `app/services/leave\_service.py` | Backend validation and duplicate-request prevention patterns |

| Notification integration | `app/services/notification\_service.py` | Webhook notification pattern |

| Database migrations | `database/` | Migration organization and schema-change practices |



Review configuration and customer-specific business rules before reusing any code.



\## 3. Reusable tests



| Asset | Location | Potential reuse |

|---|---|---|

| Application tests | `tests/` | API, service and regression-test patterns |

| Duplicate tool-call tests | `tests/test\_day28\_duplicate\_tool\_calls.py` | Preventing repeated state-changing operations |

| Intent detection tests | `tests/test\_day28\_intent\_detection.py` | Testing intent classification |

| Poisoned-document tests | `tests/test\_day28\_poisoned\_document.py` | Testing retrieval against malicious document content |

| Schema validation tests | `tests/test\_day28\_schema\_validation.py` | Rejecting invalid request structures |

| Leave-service tests | `tests/test\_leave\_service.py` | Leave validation and workflow regression testing |



Use synthetic test data and adapt expected behavior to the next customer's requirements.



\## 4. Reusable documentation and templates



| Asset | Location | Potential reuse |

|---|---|---|

| High-level architecture | `docs/architecture.md` | Architecture document structure |

| Security and safety notes | `docs/day28/` | Security testing and control documentation |

| Pilot documentation | `docs/day36/` | Client discovery, pilot brief and technical design structure |

| Status and change-request documents | `docs/day37/` | Weekly reporting and scope-change communication |

| App-scan workbook | `docs/day38/app\_scan\_workbook.md` | Security scan evidence recording |

| Handover checklist | `docs/day38/handover\_checklist.md` | Handover acceptance checklist |

| Operations runbook | `docs/day38/runbook.md` | Startup, health checks and troubleshooting |

| Reuse note | `docs/day38/reuse\_note.md` | Reuse inventory template |



\## 5. Reusable delivery practices



\- Record customer assumptions and obtain confirmation.

\- Keep application roles separate from customer-specific eligibility categories.

\- Deny access when authoritative eligibility cannot be verified.

\- Screen sensitive information before sending content to an LLM.

\- Keep authorization and business decisions in backend code.

\- Use synthetic data for security testing.

\- Run regression tests after changes.

\- Record security findings and unresolved risks.

\- Document rollback and verify recovery steps.

\- Obtain approval before implementing material scope changes.



\## 6. What must be redesigned for a new customer



Do not copy these items without review:



\- Customer identity and staff-directory integrations.

\- Authentication tenant, credentials and role mappings.

\- HR policies and leave rules.

\- Customer-sensitive data detection rules.

\- Database schema and customer-specific records.

\- External webhook URLs and secrets.

\- Deployment environment and operational requirements.

\- Client approvals and contractual requirements.



\## 7. Reuse conclusion



The strongest reusable assets are the FastAPI application patterns, security and regression tests, permission-aware retrieval approach, controlled agent tools, documentation templates and delivery checklists.



A new customer implementation should reuse proven patterns while replacing customer-specific integrations, data, rules and configuration.

