
import os
from datetime import UTC, datetime, timedelta

import jwt
from dotenv import load_dotenv

# Load configuration from the project's .env file.
load_dotenv()

# Read the secret used to sign and verify JWT tokens.
SECRET_KEY = os.getenv("SESSION_SECRET")

if not SECRET_KEY or len(SECRET_KEY) < 32:
    raise RuntimeError(
        "SESSION_SECRET must be configured with at least 32 characters."
    )

# Use a fixed signing algorithm.
ALGORITHM = "HS256"

# Tokens expire after 30 minutes.
ACCESS_TOKEN_EXPIRE_MINUTES = 30


def create_access_token(user_id: str) -> str:
    """Create a signed access token for an authenticated user."""

    now = datetime.now(UTC)

    payload = {
        "sub": user_id,
        "iat": now,
        "exp": now + timedelta(minutes=ACCESS_TOKEN_EXPIRE_MINUTES),
    }

    return jwt.encode(payload, SECRET_KEY, algorithm=ALGORITHM)


def verify_access_token(token: str) -> str:
    """Verify a token and return the authenticated user's ID."""

    try:
        payload = jwt.decode(
            token,
            SECRET_KEY,
            algorithms=[ALGORITHM],
            options={"require": ["sub", "iat", "exp"]},
        )

        user_id = payload.get("sub")

        if not isinstance(user_id, str) or not user_id.strip():
            raise ValueError("Token does not contain a valid user ID.")

        return user_id

    except jwt.InvalidTokenError as exc:
        raise ValueError("Invalid or expired access token.") from exc
