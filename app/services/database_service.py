
import os

import psycopg
from dotenv import load_dotenv

# Load database settings from the project's .env file.
load_dotenv()


def get_database_connection():
    """Create and return a PostgreSQL database connection."""

    return psycopg.connect(
        host=os.getenv("POSTGRES_HOST", "localhost"),
        port=os.getenv("POSTGRES_PORT", "5436"),
        dbname=os.getenv("POSTGRES_DB"),
        user=os.getenv("POSTGRES_USER"),
        password=os.getenv("POSTGRES_PASSWORD"),
        connect_timeout=5,
    )
