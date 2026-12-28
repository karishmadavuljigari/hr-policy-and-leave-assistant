import pytest

from app.staff_access.message_screening import (
    detect_sensitive_data,
    validate_chat_message,
)


def test_detects_email():
    assert "email" in detect_sensitive_data(
        "Please contact customer@example.com"
    )


def test_detects_phone():
    assert "phone" in detect_sensitive_data(
        "Call the customer at +91 9876543210"
    )


def test_detects_valid_payment_card():
    assert "payment_card" in detect_sensitive_data(
        "Process card 4111111111111111"
    )


def test_ignores_invalid_card_checksum():
    assert "payment_card" not in detect_sensitive_data(
        "Reference 4111111111111112"
    )


def test_blocked_message_does_not_expose_sensitive_value():
    with pytest.raises(ValueError) as error:
        validate_chat_message(
            "Customer email is customer@example.com"
        )

    assert "customer@example.com" not in str(error.value)
    assert "customer-sensitive information" in str(error.value)


def test_safe_message_is_allowed():
    validate_chat_message("What is the annual leave policy?")