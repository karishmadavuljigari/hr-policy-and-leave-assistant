# HR Policy and Leave Assistant

An AI-powered HR self-service application that helps employees retrieve HR policy information, check leave balances, submit leave requests, and track approval outcomes.

The application uses Retrieval-Augmented Generation (RAG), role-based access control, human approval, and workflow automation.

## 1. Project objectives

- Answer HR policy questions using retrieved company policy documents.

- Provide answers with document and section citations.

- Prevent employees from accessing manager-restricted policy information.

- Allow employees to view their own leave balances and request history.

- Allow employees to submit leave requests.

- Require an authorised manager to approve or reject leave requests.

- Maintain an audit trail of important leave actions.

- Notify the manager workflow when a leave request is submitted.

## 2. Technology stack

| Component | Technology |

|---|---|

| Backend API | FastAPI |

| Frontend | Streamlit |

| Database | PostgreSQL |

| Vector search | pgvector |

| Embeddings and LLM | Google Gemini |

| Agent tools | Gemini function calling |

| Workflow automation | n8n |

| Validation | Pydantic |

| Authentication | JWT |

| Password hashing | Argon2 |

| Testing | Pytest |

| Code quality | Ruff |

| Containerisation | Docker Compose |

## 3. Architecture overview

1\. Employees and managers interact with the Streamlit interface.

2\. Streamlit sends authenticated requests to the FastAPI backend.

3\. FastAPI validates JWT authentication and user permissions.

4\. The RAG service retrieves authorised policy chunks from PostgreSQL using pgvector.

5\. Gemini generates structured answers with citations.

6\. Leave requests are validated and stored in PostgreSQL.

7\. Managers review pending requests and make approval decisions.

8\. Important actions are recorded in the audit log.

9\. The leave notification service sends request information to the n8n webhook workflow.

\*\*Security principle:\*\* Access control is enforced by the backend and database retrieval filters, not by the frontend or the AI model.

## 4. Prerequisites

Install the following before running the application:

- Python 3.12

- Docker Desktop

- Git

- A Google Gemini API key

Docker Desktop must be running before starting the database and n8n containers.

## 5. Clone the project

```cmd

git clone https://github.com/Davuljigari-Karishma/salesforce.git hr_policy_assistant_capstone
cd hr_policy_assistant_capstone

```

Replace the repository placeholder with the actual GitHub repository URL.

## 6. Create and activate a virtual environment

```cmd

python -m venv .venv

.venv\\Scripts\\activate

```

Install the project dependencies:

```cmd

python -m pip install --upgrade pip

python -m pip install -r requirements.txt

```

## 7. Configure environment variables

Create a local environment file:

```cmd

copy .env.example .env

```

Update `.env` with your own configuration:

- `GOOGLE\_API\_KEY`: Google Gemini API key.

- `POSTGRES\_DB`: PostgreSQL database name.

- `POSTGRES\_USER`: PostgreSQL username.

- `POSTGRES\_PASSWORD`: Local database password.

- `POSTGRES\_HOST`: Database host, normally `localhost`.

- `POSTGRES\_PORT`: Host database port, normally `5436`.

- `SESSION\_SECRET`: Random secret of at least 32 characters.

- `N8N\_WEBHOOK\_URL`: Local n8n webhook URL.

- `N8N\_WEBHOOK\_SECRET`: Shared webhook authentication secret.

Keep `.env` private. Never commit API keys, passwords, JWT secrets, or webhook credentials.

The `.env.example` file contains placeholders only.

## 8. Start PostgreSQL and n8n

Start Docker Desktop, then run:

```cmd

docker compose up -d db n8n

```

Check the container status:

```cmd

docker compose ps

```

PostgreSQL is exposed on host port `5436`.

The n8n editor is available at:

`http://localhost:5679`

## 9. Initialise the database

The consolidated database schema is:

`database/schema.sql`

It creates the required tables, constraints, indexes, and vector storage structures.

From the project root, run these commands in Windows CMD, in the following order:

```cmd

type database\\schema.sql | docker compose exec -T db psql -U hr\_assistant\_user -d hr\_assistant\_db

type database\\seed\_employees.sql | docker compose exec -T db psql -U hr\_assistant\_user -d hr\_assistant\_db

type database\\seed\_roles.sql | docker compose exec -T db psql -U hr\_assistant\_user -d hr\_assistant\_db

type database\\seed\_leave\_balances.sql | docker compose exec -T db psql -U hr\_assistant\_user -d hr\_assistant\_db

type database\\seed\_policy\_documents.sql | docker compose exec -T db psql -U hr\_assistant\_user -d hr\_assistant\_db

type database\\seed\_policy\_topics.sql | docker compose exec -T db psql -U hr\_assistant\_user -d hr\_assistant\_db

```

The database username and database name in these commands must match your `.env` and Docker Compose configuration.

The consolidated schema already includes the current database changes. The separate migration files are retained as migration history and should not be applied again to a fresh database initialised with this schema.

## 10. Create demo login accounts

Run:

```cmd

python scripts\\create\_demo\_users.py

```

This creates local demo credentials for the configured employee, manager, and HR administrator accounts.

The generated credentials are stored in:

`docs/demo\_credentials.txt`

Keep this file private. It is excluded through `.gitignore`. Do not upload it to GitHub.

Running the script again resets the demo passwords.

## 11. Prepare and ingest HR policies

Policy source documents are stored in:

`data/policies/`

First, verify the policy documents and chunk preparation:

```cmd

python scripts\\prepare\_policy\_ingestion.py

```

Then generate embeddings and store policy chunks:

```cmd

python scripts\\ingest\_policies.py

```

The ingestion process:

- Matches active policy records with Markdown files.

- Splits policy documents into sections and chunks.

- Generates Gemini embeddings in batches.

- Stores the embeddings in PostgreSQL using pgvector.

- Replaces existing chunks transactionally.

A valid Gemini API key is required.

## 12. Configure the n8n workflow

Import the exported workflow:

`workflows/hr\_leave\_notification.json`

Configure the webhook authentication credential in n8n using the same secret configured in `N8N\_WEBHOOK\_SECRET`.

The workflow receives leave-request information and structures the manager notification payload.

The manager can review pending requests through the authenticated manager interface and API.

Note: The current workflow does not send an external email or push notification. It processes the webhook and structures the notification data.

## 13. Run the backend

From the project root, activate the virtual environment and run:

```cmd

python -m uvicorn app.main:app --reload

```

Backend address:

`http://127.0.0.1:8000`

API documentation:

`http://127.0.0.1:8000/docs`

Health endpoint:

`http://127.0.0.1:8000/health`

## 14. Run the frontend

Open another CMD window, navigate to the project directory, activate the virtual environment, and run:

```cmd

python -m streamlit run ui\\app.py

```

Frontend address:

`http://localhost:8501`

The interface provides role-specific employee and manager functionality.

## 15. Testing and evaluation

Run the automated test suite:

```cmd

python -m pytest -v

```

Run code-quality checks:

```cmd

ruff check .

```

Run the golden-set evaluation:

```cmd

python evaluation\\run\_evaluation.py

```

The evaluation checks policy answers, citations, access denials, and unsupported questions using employee and manager demo accounts.

Evaluation cases:

`evaluation/golden\_set.json`

Evaluation results:

`evaluation/results/evaluation\_results.json`

The recorded evaluation result is 15 passed out of 15 cases (100%).

See `docs/evaluation\_report.md` for the evaluation summary.

## 16. Security principles

- JWT authentication protects API endpoints.

- Passwords are stored as Argon2 hashes.

- Role-based access control is enforced by the backend.

- Restricted policy retrieval is filtered before content reaches the LLM.

- Employees cannot access manager-only policy information.

- Leave requests require an authorised human decision.

- The AI agent cannot independently approve or reject leave requests.

- Leave decisions and submissions are recorded in the audit log.

- API keys, passwords, and secrets must never be committed to Git.

## 17. Project documentation

The `docs/` directory contains supporting project documentation, including:

- Evaluation report

- Concurrency test results

- Demo credentials (private local file; excluded from Git)

The `workflows/` directory contains the exported n8n workflow.

The `database/` directory contains the database schema, seed data, and migrations.

## 18. Current project status

The application includes:

- FastAPI backend and Streamlit frontend.

- Authenticated employee and manager experiences.

- Role-aware RAG with citations.

- Leave balance and request management.

- Human approval and rejection workflow.

- Audit logging.

- Gemini-powered agent tools.

- n8n webhook integration.

- Automated tests and golden-set evaluation.

This project is an educational capstone prototype using synthetic HR data. It is not intended to replace a production HR management system.
