
import os
from pathlib import Path

import psycopg
from dotenv import load_dotenv

from app.rag.chunking_service import chunk_markdown

# Load database settings from the project's .env file.
load_dotenv()

POLICY_FOLDER = Path("data/policies")


def prepare_policy_ingestion():
    """Match active database policies with their Markdown chunks."""

    connection = psycopg.connect(
        host=os.getenv("POSTGRES_HOST", "localhost"),
        port=os.getenv("POSTGRES_PORT", "5436"),
        dbname=os.getenv("POSTGRES_DB"),
        user=os.getenv("POSTGRES_USER"),
        password=os.getenv("POSTGRES_PASSWORD"),
    )

    try:
        with connection.cursor() as cursor:
            cursor.execute(
                """
                SELECT document_id, filename, access_level
                FROM policy_documents
                WHERE status = 'active'
                ORDER BY document_id;
                """
            )

            policies = cursor.fetchall()

        prepared_policies = []
        total_chunks = 0

        for document_id, filename, access_level in policies:

            # Prevent filenames from pointing outside the policy folder.
            if Path(filename).name != filename:
                raise ValueError(
                    f"Invalid policy filename: {filename}"
                )

            policy_path = POLICY_FOLDER / filename

            if not policy_path.is_file():
                raise FileNotFoundError(
                    f"Policy file not found: {policy_path}"
                )

            markdown_text = policy_path.read_text(
                encoding="utf-8"
            )

            chunks = chunk_markdown(markdown_text)

            if not chunks:
                raise ValueError(
                    f"No chunks generated for {filename}"
                )

            prepared_policies.append(
                {
                    "document_id": document_id,
                    "filename": filename,
                    "access_level": access_level,
                    "chunks": chunks,
                }
            )

            total_chunks += len(chunks)

            print(
                f"PASS | {document_id} | {filename} | "
                f"Access: {access_level} | "
                f"Chunks: {len(chunks)}"
            )

        print("\nINGESTION PREPARATION SUMMARY")
        print("-----------------------------")
        print("Active policies:", len(prepared_policies))
        print("Total chunks:", total_chunks)
        print("Database metadata and files matched successfully.")

        return prepared_policies

    finally:
        connection.close()


if __name__ == "__main__":
    prepare_policy_ingestion()
