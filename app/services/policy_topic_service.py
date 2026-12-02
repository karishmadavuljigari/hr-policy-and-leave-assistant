import re

from app.services.database_service import get_database_connection

ROLE_LEVELS = {
    "employee": 1,
    "manager": 2,
    "hr_admin": 3,
}


def normalize_text(value: str) -> str:
    """Normalize text for consistent phrase matching."""
    value = value.lower()
    value = re.sub(r"[^a-z0-9]+", " ", value)
    return " ".join(value.split())


def find_restricted_topic(
    question: str,
    user_role: str,
) -> dict | None:
    """
    Find a curated topic that the authenticated user cannot access.

    Returns the matched topic details, or None when no restricted
    topic matches or the user's role has sufficient access.
    """

    if user_role not in ROLE_LEVELS:
        raise ValueError("Invalid user role.")

    normalized_question = normalize_text(question)

    connection = get_database_connection()

    try:
        with connection.cursor() as cursor:
            cursor.execute(
                """
                SELECT
                    topic_key,
                    topic_name,
                    alternative_phrases,
                    document_id,
                    required_role
                FROM policy_topics
                """
            )

            topics = cursor.fetchall()

        for topic in topics:
            (
                topic_key,
                topic_name,
                alternative_phrases,
                document_id,
                required_role,
            ) = topic

            required_level = ROLE_LEVELS[required_role]
            user_level = ROLE_LEVELS[user_role]

            # Managers and HR admins can access manager-level topics.
            if user_level >= required_level:
                continue

            phrases = [topic_name, *alternative_phrases]

            for phrase in phrases:
                normalized_phrase = normalize_text(phrase)

                if normalized_phrase and re.search(
                    rf"\b{re.escape(normalized_phrase)}\b",
                    normalized_question,
                ):
                    return {
                        "topic_key": topic_key,
                        "topic_name": topic_name,
                        "document_id": document_id,
                        "required_role": required_role,
                    }

        return None

    finally:
        connection.close()