\# Day 34 – LLM Cost Control Quick Start



\## Purpose



This guide explains how to run and verify the HR assistant's LLM cost-control features.



\## 1. Environment setup



Activate the existing virtual environment:



```cmd

.venv\\Scripts\\activate

```



Ensure the environment variables are configured using `.env.example` as a reference. Never commit API keys or secrets.



\## 2. Run the application



Start the FastAPI application using the project's configured startup command.



Verify its health endpoint:



```cmd

curl http://127.0.0.1:8000/health

```



\## 3. Cost-control features



The LLM gateway provides:



\- Primary and fallback model selection.

\- Per-user daily budget enforcement.

\- Token usage and request-cost tracking.

\- Global kill-switch enforcement.

\- Lower-cost model routing for simpler questions.



\## 4. Run verification tests



Run gateway tests:



```cmd

.venv\\Scripts\\python.exe -m pytest tests\\test\_llm\_gateway.py -q

```



Run batch evaluation tests:



```cmd

.venv\\Scripts\\python.exe -m pytest tests\\test\_batch\_evaluation.py -q

```



Run all tests:



```cmd

.venv\\Scripts\\python.exe -m pytest -q

```



Run code-quality checks:



```cmd

.venv\\Scripts\\python.exe -m ruff check .

```



\## 5. Generate the offline cost report



```cmd

.venv\\Scripts\\python.exe evaluation\\build\_cost\_100.py

```



This creates:



\- `evaluation/cost\_100\_questions.json`

\- `evaluation/cost\_100\_report.txt`



The script calculates estimates without calling Gemini.



\## 6. Operational safety



\- Keep the daily budget configured.

\- Monitor request-cost logs.

\- Use the kill switch during an incident.

\- Verify fallback behavior before deployment.

\- Never expose credentials in logs or reports.
