from pgvector.psycopg import register_vector

from app.services.database_service import get_database_connection
from app.services.embedding_service import embed_query

question = "What happens when an employee commits misconduct or violates workplace rules?"

# Convert the question into a vector.
embedding = embed_query(question)

# Connect to PostgreSQL and register pgvector support.
connection = get_database_connection()
register_vector(connection)

try:
    with connection.cursor() as cursor:
        cursor.execute(
            """
            SELECT
                pd.document_id,
                pc.section,
                pc.embedding <=> %s::vector AS distance
            FROM policy_chunks AS pc
            JOIN policy_documents AS pd
                ON pc.document_id = pd.document_id
            WHERE
                pc.access_level = 'manager'
                AND pd.status = 'active'
            ORDER BY distance ASC
            LIMIT 5
            """,
            (embedding,),
        )

        for row in cursor.fetchall():
            print(
                row[0],
                "|",
                row[1],
                "| distance:",
                round(float(row[2]), 4),
            )
finally:
    connection.close()