
import os

import psycopg
from dotenv import load_dotenv
from pgvector.psycopg import register_vector

from app.services.embedding_service import embed_document
from scripts.prepare_policy_ingestion import prepare_policy_ingestion

load_dotenv()


def test_vector_storage():
    # Prepare the policy chunks using our existing pipeline.
    policies = prepare_policy_ingestion()

    # Select only the first chunk of the first policy.
    policy = policies[0]
    chunk = policy["chunks"][0]

    print("\nGenerating one Gemini embedding...")

    # Convert the policy text into a 1536-dimensional vector.
    embedding = embed_document(chunk["content"])

    print("Embedding dimensions:", len(embedding))

    # Connect to PostgreSQL.
    connection = psycopg.connect(
        host=os.getenv("POSTGRES_HOST", "localhost"),
        port=os.getenv("POSTGRES_PORT", "5436"),
        dbname=os.getenv("POSTGRES_DB"),
        user=os.getenv("POSTGRES_USER"),
        password=os.getenv("POSTGRES_PASSWORD"),
        connect_timeout=5,
    )

    try:
        # Register PostgreSQL's vector data type with Python.
        register_vector(connection)

        with connection.cursor() as cursor:
            cursor.execute(
                """
                INSERT INTO policy_chunks (
                    document_id,
                    chunk_index,
                    section,
                    content,
                    access_level,
                    embedding
                )
                VALUES (%s, %s, %s, %s, %s, %s)
                RETURNING chunk_id, vector_dims(embedding);
                """,
                (
                    policy["document_id"],
                    chunk["chunk_index"],
                    chunk["section"],
                    chunk["content"],
                    policy["access_level"],
                    embedding,
                ),
            )

            result = cursor.fetchone()

            print("Temporary chunk ID:", result[0])
            print("Stored vector dimensions:", result[1])

        # Undo the test insertion.
        connection.rollback()

        print("\nTest insertion rolled back successfully.")

    finally:
        connection.close()


if __name__ == "__main__":
    test_vector_storage()
