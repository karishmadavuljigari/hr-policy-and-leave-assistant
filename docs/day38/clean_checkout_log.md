\# Day 38 — Clean Checkout Verification Log



\*\*Date:\*\* 30 December 2026  

\*\*Repository:\*\* hr-policy-and-leave-assistant  

\*\*Branch:\*\* day38-handover  

\*\*Clean checkout:\*\* `hr\_policy\_assistant\_day38\_clean`



\## 1. Python environment



\- Python version: 3.12.10

\- Created a separate `.venv` for the clean checkout.

\- Installed project requirements.

\- `python -m pip check`: No broken requirements found.



\## 2. Automated checks



| Check | Result |

|---|---|

| `python -m pytest -q` | 115 passed, 1 warning |

| `ruff check .` | All checks passed |

| Bandit | 0 High, 1 Medium, 1 Low |

| pip-audit | 1 known vulnerability reported |



\### Security scan observations



\- Bandit Medium: B310 at `app/services/notification\_service.py` for `urlopen`. Review webhook URL scheme and host validation before external production use.

\- Bandit Low: B105 at `app/services/login\_service.py`; `"bearer"` is the standard OAuth token type.

\- pip-audit: Pillow 13.0.0, CVE-2026-137940. No fix version was reported by the scan. Monitor for an available fix, check compatibility, then upgrade and rescan.

\- The OpenTelemetry deprecation warning from pytest is recorded for follow-up.



\## 3. Docker Compose verification



\- `docker compose config --services` completed successfully.

\- The clean checkout was started using a local-only override file:

&#x20; `docker-compose.clean.yml`

\- Separate container names, ports and volumes were used to avoid interfering with the original project.



Clean checkout ports:

\- PostgreSQL: 55436

\- n8n: 15679

\- FastAPI: 18001



The clean checkout containers started successfully. PostgreSQL reported healthy.



\## 4. Service checks



| Service | Verification | Result |

|---|---|---|

| FastAPI | `curl http://localhost:18001/health` | Healthy |

| n8n | `curl -I http://localhost:15679/healthz` | HTTP 200 |

| Streamlit | `curl -I http://localhost:18501` | HTTP 200 |



Streamlit was started separately because it is not a Docker Compose service in this project.



The original project uses port 8501. Its process was left untouched.



\## 5. Isolation and repository status



\- Original project containers were not stopped or modified.

\- Clean checkout used separate container names and volumes.

\- The local override file is intentionally untracked and must not be committed.

\- Temporary local environment values were used for clean-checkout testing. No secret values are recorded in this document.



\## 6. Limitations and outstanding items



\- The course `/app-scan` command was not verified or executed. Bandit and pip-audit are supporting local checks, not a replacement for that scan.

\- This verification was performed locally, not in a client sandbox or production environment.

\- Streamlit received an HTTP 200 response; a complete end-to-end UI workflow was not verified here.

\- Live C2 staff-directory integration and client approval remain pending.

\- The Pillow vulnerability requires monitoring and a compatible dependency update when a verified fix is available.

\- The Bandit B310 finding requires review before external production deployment.



\## 7. Clean-checkout startup command



Use the following command for this isolated local stack:



```cmd

docker compose -f docker-compose.yml -f docker-compose.clean.yml up -d

