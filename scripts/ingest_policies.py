import os
import time

import psycopg
from dotenv import load_dotenv
from pgvector.psycopg import register_vector

from app.services.embedding_service import embed_documents
from scripts.prepare_policy_ingestion import prepare_policy_ingestion

load_dotenv()

BATCH_SIZE = 8


def ingest_policies():
    """Generate policy embeddings and store all chunks in PostgreSQL."""

    # Step 1: Prepare all active policy documents.
    policies = prepare_policy_ingestion()

    # Step 2: Flatten chunks while retaining their metadata.
    records = []

    for policy in policies:
        for chunk in policy["chunks"]:
            records.append(
                {
                    "document_id": policy["document_id"],
                    "chunk_index": chunk["chunk_index"],
                    "section": chunk["section"],
                    "content": chunk["content"],
                    "access_level": policy["access_level"],
                }
            )

    print(f"\nTotal chunks to embed: {len(records)}")
    print(f"Batch size: {BATCH_SIZE}")

    # Step 3: Generate embeddings in batches with rate limiting.
    for start in range(0, len(records), BATCH_SIZE):
        batch = records[start:start + BATCH_SIZE]

        texts = [record["content"] for record in batch]

        vectors = embed_documents(texts)

        if len(vectors) != len(batch):
            raise RuntimeError("Embedding count does not match batch size.")

        for record, vector in zip(batch, vectors):
            record["embedding"] = vector

        completed = min(start + len(batch), len(records))

        print(f"Embedded {completed}/{len(records)} chunks")

        # Pause between batches to respect the Gemini free-tier quota.
        if completed < len(records):
            time.sleep(7)


    # Step 4: Connect to PostgreSQL.
    connection = psycopg.connect(
        host=os.getenv("POSTGRES_HOST", "localhost"),
        port=os.getenv("POSTGRES_PORT", "5436"),
        dbname=os.getenv("POSTGRES_DB"),
        user=os.getenv("POSTGRES_USER"),
        password=os.getenv("POSTGRES_PASSWORD"),
        connect_timeout=5,
    )

    try:
        register_vector(connection)

        # Step 5: Replace existing chunks atomically.
        with connection.transaction(), connection.cursor() as cursor:

            for policy in policies:
                cursor.execute(
                    """
                        DELETE FROM policy_chunks
                        WHERE document_id = %s;
                        """,
                    (policy["document_id"],),
                )

            cursor.executemany(
                """
                    INSERT INTO policy_chunks (
                        document_id,
                        chunk_index,
                        section,
                        content,
                        access_level,
                        embedding
                    )
                    VALUES (%s, %s, %s, %s, %s, %s);
                    """,
                [
                    (
                        record["document_id"],
                        record["chunk_index"],
                        record["section"],
                        record["content"],
                        record["access_level"],
                        record["embedding"],
                    )
                    for record in records
                ],
            )

            cursor.execute(
                """
                    SELECT COUNT(*)
                    FROM policy_chunks
                    WHERE document_id = ANY(%s);
                    """,
                ([policy["document_id"] for policy in policies],),
            )

            stored_count = cursor.fetchone()[0]

            if stored_count != len(records):
                raise RuntimeError(
                    f"Expected {len(records)} stored chunks, "
                    f"found {stored_count}."
                )

        print("\nPOLICY INGESTION COMPLETED")
        print("--------------------------")
        print("Policies processed:", len(policies))
        print("Chunks embedded:", len(records))
        print("Chunks stored:", stored_count)

    finally:
        connection.close()


if __name__ == "__main__":
    ingest_policies()
