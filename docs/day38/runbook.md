\# Day 38 — Operations Runbook



\*\*Project:\*\* HR Policy and Leave Assistant  

\*\*Date:\*\* 30 December 2026  

\*\*Branch:\*\* day38-handover



\## 1. Prerequisites



\- Windows with Docker Desktop.

\- Git.

\- Python 3.12.

\- Access to the project repository.

\- Valid environment configuration and API credentials.

\- Docker Compose available through Docker Desktop.



Never commit `.env` files, API keys, database passwords or other secrets.



\## 2. Start the application



Open CMD in the project directory.



Check Docker:



```cmd

docker version

docker compose version

```



Start the services:



```cmd

docker compose up -d

```



Check service status:



```cmd

docker compose ps

```



Expected Docker Compose services:

\- db

\- api

\- n8n



Streamlit is not listed as a Docker Compose service in the current configuration. Verify its startup method separately.



\## 3. Verify application health



Check the FastAPI health endpoint:



```cmd

curl http://localhost:8000/health

```



Expected response:



```json

{"status":"healthy","service":"HR Policy and Leave Assistant"}

```



Check Streamlit:



```cmd

curl -I http://localhost:8501

```



A successful HTTP response indicates that the interface is responding.



Check n8n:



```cmd

curl -I http://localhost:5679

```



\## 4. Run automated tests



Activate the virtual environment if it is not already active:



```cmd

.venv\\Scripts\\activate

```



Run the complete test suite:



```cmd

python -m pytest -q

```



Run Ruff:



```cmd

ruff check .

```



Record the actual output and date in the handover evidence. Do not copy historical test counts as current results.



\## 5. Security scan commands



Run Bandit:



```cmd

bandit -r app scripts

```



Run dependency auditing:



```cmd

pip-audit -r requirements.txt

```



Record all findings, including unresolved findings and accepted risks.



The course `/app-scan` must be completed separately when available. Local scanners do not prove that the course scan has been completed.



\## 6. Stop the application



```cmd

docker compose down

```



This stops and removes containers and the Compose network. Named volumes are not removed by this command.



Do not use `docker compose down -v` unless database-volume deletion is explicitly approved.



\## 7. Troubleshooting



\### API is unavailable



```cmd

docker compose ps

docker compose logs --tail=100 api

```



Check whether the API container is running and inspect its recent logs.



\### Database is unavailable



```cmd

docker compose logs --tail=100 db

```



Check the PostgreSQL logs for connection or startup errors.



\### Streamlit is unavailable



Open the Streamlit URL in your browser:



```text

http://localhost:8501

```



Check whether the Streamlit process is running separately. Streamlit is not a Docker Compose service in the current configuration.



\### n8n notification issue



```cmd

docker compose logs --tail=100 n8n

```



Verify the webhook URL and shared-secret configuration without printing or sharing secret values.



\## 8. Rollback procedure



1\. Stop deployment changes.

2\. Identify the last approved release tag or commit.

3\. Confirm the target version with the project owner.

4\. Restore the approved version using the team's release procedure.

5\. Restart services using the approved deployment configuration.

6\. Check API, UI and database health.

7\. Run critical authentication, policy and leave workflow tests.

8\. Record the rollback reason, version and verification results.



Do not delete database volumes or run destructive migrations during rollback without an approved recovery plan.



For the C2 staff-access pilot, keep access denied whenever eligibility cannot be verified. Re-enable access only after the approved integration and configuration have been restored and verified.



\## 9. Operational limitations



\- Live client staff-directory integration is pending.

\- Client approval of the C2 pilot is pending.

\- Additional sensitive-data detection categories are pending.

\- n8n currently structures notification data but does not send external email or push notifications.

\- Local test and scan results do not establish production readiness.



\## 10. Evidence to retain



\- Docker service status.

\- API and UI health-check output.

\- Full pytest output.

\- Ruff output.

\- Bandit output.

\- pip-audit output.

\- Rollback verification evidence.

\- Outstanding risks and client dependencies.

