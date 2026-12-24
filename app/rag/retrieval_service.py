
import os

import psycopg
from dotenv import load_dotenv
from opentelemetry import trace
from pgvector.psycopg import register_vector

from app.services.embedding_service import embed_query

# Load database configuration from the project's .env file.
load_dotenv()


ALLOWED_ROLES = {"employee", "manager", "hr_admin"}

MAX_RESULTS = 20

tracer = trace.get_tracer("hr_policy_assistant.retrieval")


def search_policy_chunks(
    question: str,
    user_role: str,
    limit: int = 5,
) -> list[dict]:
    """
    Retrieve relevant policy chunks that the user's role is authorised to access.

    Permissions are enforced inside PostgreSQL before policy content
    is returned to the application.
    """

    # Step 1: Validate the employee's question.
    if not question or not question.strip():
        raise ValueError("Question cannot be empty.")

    # Step 2: Validate the role supplied by the trusted backend.
    if user_role not in ALLOWED_ROLES:
        raise ValueError("Invalid user role.")

    # Step 3: Validate the requested number of results.
    if not isinstance(limit, int) or isinstance(limit, bool):
        raise TypeError("Result limit must be an integer.")

    if limit < 1 or limit > MAX_RESULTS:
        raise ValueError(
            f"Result limit must be between 1 and {MAX_RESULTS}."
        )

    # Step 4: Convert the employee's question into a vector.
    with tracer.start_as_current_span(
        "generate_query_embedding"
    ) as span:
        span.set_attribute("gen_ai.operation.name", "embeddings")
        span.set_attribute("gen_ai.provider.name", "google")
        span.set_attribute(
            "gen_ai.request.model",
            os.getenv(
                "GEMINI_EMBEDDING_MODEL",
                "gemini-embedding-001",
            ),
        )

        query_embedding = embed_query(question)

    # Step 5: Search PostgreSQL for authorised policy chunks.
    with tracer.start_as_current_span(
        "postgres_policy_search"
    ) as span:
        span.set_attribute("db.system.name", "postgresql")
        span.set_attribute("db.operation.name", "SELECT")

        connection = psycopg.connect(
            host=os.getenv("POSTGRES_HOST", "localhost"),
            port=os.getenv("POSTGRES_PORT", "5436"),
            dbname=os.getenv("POSTGRES_DB"),
            user=os.getenv("POSTGRES_USER"),
            password=os.getenv("POSTGRES_PASSWORD"),
            connect_timeout=5,
        )

        try:
            # Allow Python to send vectors to PostgreSQL's pgvector column.
            register_vector(connection)

            with connection.cursor() as cursor:
                cursor.execute(
                    """
                    WITH query_vector AS (
                        SELECT %s::vector AS embedding
                    )
                    SELECT
                        pd.document_id,
                        pd.title,
                        pc.section,
                        pc.content,
                        pc.access_level,
                        pc.embedding <=> qv.embedding AS cosine_distance,
                        pc.chunk_id
                    FROM policy_chunks AS pc
                    JOIN policy_documents AS pd
                        ON pc.document_id = pd.document_id
                    CROSS JOIN query_vector AS qv
                    WHERE
                        pd.status = 'active'
                        AND pd.effective_date <= CURRENT_DATE
                        AND (
                            pc.access_level = 'employee'
                            OR (
                                %s IN ('manager', 'hr_admin')
                                AND pc.access_level = 'manager'
                            )
                        )
                    ORDER BY pc.embedding <=> qv.embedding ASC
                    LIMIT %s;
                    """,
                    (
                        query_embedding,
                        user_role,
                        limit,
                    ),
                )

                rows = cursor.fetchall()

                # Convert database rows into easy-to-use dictionaries.
                results = []

                for row in rows:
                    results.append(
                        {
                            "document_id": row[0],
                            "title": row[1],
                            "section": row[2],
                            "content": row[3],
                            "access_level": row[4],
                            "cosine_distance": float(row[5]),
                            "chunk_id": row[6],
                        }
                    )

                span.set_attribute(
                    "app.retrieval.result_count",
                    len(results),
                )

                return results

        finally:
            connection.close()
