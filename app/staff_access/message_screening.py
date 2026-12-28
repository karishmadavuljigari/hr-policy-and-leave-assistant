import re

PATTERNS = {
    "email": re.compile(
        r"\b[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Za-z]{2,}\b"
    ),
    "phone": re.compile(
        r"(?<!\w)(?:\+?\d{1,3}[-.\s]?)?"
        r"(?:\d[-.\s]?){9,12}\d(?!\w)"
    ),
    "payment_card": re.compile(
        r"(?<!\d)(?:\d[ -]?){13,19}(?!\d)"
    ),
}


def _passes_luhn(number: str) -> bool:
    """Validate a possible payment card number."""
    digits = [int(char) for char in number if char.isdigit()]

    if not 13 <= len(digits) <= 19:
        return False

    checksum = 0

    for index, digit in enumerate(reversed(digits)):
        if index % 2 == 1:
            digit *= 2
            if digit > 9:
                digit -= 9
        checksum += digit

    return checksum % 10 == 0


def detect_sensitive_data(message: str) -> list[str]:
    """Return detected sensitive-data categories, never the matched values."""

    detected = []

    if PATTERNS["email"].search(message):
        detected.append("email")

    if PATTERNS["phone"].search(message):
        detected.append("phone")

    for match in PATTERNS["payment_card"].finditer(message):
        if _passes_luhn(match.group()):
            detected.append("payment_card")
            break

    return detected


def validate_chat_message(message: str) -> None:
    """Reject messages containing detectable sensitive information."""

    detected = detect_sensitive_data(message)

    if detected:
        raise ValueError(
            "Message blocked because it may contain customer-sensitive information."
        )