\# Day 35 - Operations Runbook



Project: HR Policy and Leave Assistant

Date: 28 December 2026



\## 1. Start the application



Open CMD in the project directory.



Start database and n8n:

docker compose up -d db n8n



Check containers:

docker compose ps



Start Jaeger in a separate CMD:

cd /d "C:\\Users\\Karishma Davuljigari\\Downloads\\hr\_policy\_assistant\_capstone\\day33\\jaeger"

docker compose up -d



Start FastAPI in a separate CMD:

cd /d "C:\\Users\\Karishma Davuljigari\\Downloads\\hr\_policy\_assistant\_capstone"

.venv\\Scripts\\python.exe -m uvicorn app.main:app --reload



Start Streamlit in another CMD:

cd /d "C:\\Users\\Karishma Davuljigari\\Downloads\\hr\_policy\_assistant\_capstone"

.venv\\Scripts\\python.exe -m streamlit run ui\\app.py



\## 2. Health checks



API health:

http://127.0.0.1:8000/health



API documentation:

http://127.0.0.1:8000/docs



Streamlit:

http://localhost:8501



Jaeger:

http://localhost:16686



Expected API health response:

{"status":"healthy","service":"HR Policy and Leave Assistant"}



\## 3. Stop the application



Stop FastAPI and Streamlit using Ctrl+C in their CMD windows.



Stop Jaeger:

cd /d "C:\\Users\\Karishma Davuljigari\\Downloads\\hr\_policy\_assistant\_capstone\\day33\\jaeger"

docker compose stop



Stop database and n8n from the project directory:

docker compose stop db n8n



Do not use docker compose down -v because it can delete persistent volumes.



\## 4. Deployment procedure



Deployment to production is not currently configured.



For a future release:

1\. Confirm the approved Git commit.

2\. Run automated tests and Ruff.

3\. Take and validate a database backup.

4\. Review environment variables and secrets.

5\. Apply reviewed database migrations.

6\. Deploy the approved application version.

7\. Check API health, logs, tracing and budget controls.

8\. Record the release commit and verification results.



Never deploy directly from an uncommitted working directory.



\## 5. Rollback procedure



Code rollback rehearsal:

Use the isolated Git worktree documented in

day35\_rollback\_rehearsal.md.



For an actual deployment:

1\. Stop or withdraw the affected release.

2\. Redeploy the last approved application version.

3\. Verify the health endpoint.

4\. Check logs and traces.

5\. Confirm database compatibility before any database rollback.



Do not delete or recreate production database volumes.

Database restoration requires an approved recovery plan.



\## 6. Incident handover



Escalation order:



1\. Application operator:

&#x20;  Check API health, application logs and recent changes.



2\. Technical lead:

&#x20;  Check service availability, database connectivity,

&#x20;  traces and deployment status.



3\. Database owner:

&#x20;  Check PostgreSQL health, backup validity and restore needs.



4\. AI/platform owner:

&#x20;  Check Gemini errors, token usage, budget limits,

&#x20;  fallback model and global kill switch.



5\. Project mentor or designated incident owner:

&#x20;  Coordinate communication and approve recovery decisions.



\## 7. First checks during an incident



\- Is the API health endpoint returning HTTP 200?

\- Are PostgreSQL and n8n containers healthy?

\- Are recent errors visible in application logs?

\- Are traces appearing in Jaeger?

\- Is the LLM budget exhausted or kill switch active?

\- Was there a recent code, configuration or migration change?



Record incident time, symptoms, affected users,

actions taken, owner and resolution.



\## 8. Ownership and contacts



Application operator: \[Assign name]

Technical lead: \[Assign name]

Database owner: \[Assign name]

AI/platform owner: \[Assign name]

Incident coordinator: \[Assign name]



Replace placeholders with the actual project contacts

before a live pilot.



\## 9. Day 35 operational status



API health: Verified HTTP 200.

PostgreSQL: Running and healthy.

n8n: Running.

Jaeger: Running; API traces observed.

Database backup: Created and validated.

Database restore: Verified in isolated test database.

Git rollback: Rehearsed in isolated worktree.

Production deployment: Not configured.



Final status: Local operational checks and recovery

rehearsals completed. Production readiness requires

deployment configuration and assigned incident contacts.

