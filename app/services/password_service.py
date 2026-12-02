
from pwdlib import PasswordHash

# Create one reusable Argon2 password hasher.
password_hasher = PasswordHash.recommended()


def hash_password(password: str) -> str:
    """Convert a plain-text password into a secure password hash."""

    if not password or len(password) < 12:
        raise ValueError("Password must contain at least 12 characters.")

    return password_hasher.hash(password)


def verify_password(password: str, stored_hash: str) -> bool:
    """Check whether a password matches its stored hash."""

    if not password or not stored_hash:
        return False

    return password_hasher.verify(password, stored_hash)
