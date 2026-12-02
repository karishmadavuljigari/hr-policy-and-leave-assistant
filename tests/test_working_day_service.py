
from datetime import date

import pytest

from app.services.working_day_service import calculate_working_days


def test_friday_to_monday_excludes_weekend(monkeypatch):
    monkeypatch.setattr(
        "app.services.working_day_service.get_active_holidays",
        lambda start_date, end_date: set(),
    )

    result = calculate_working_days(
        date(2026, 12, 4),
        date(2026, 12, 7),
    )

    assert result == 2


def test_weekdays_exclude_active_public_holiday(monkeypatch):
    monkeypatch.setattr(
        "app.services.working_day_service.get_active_holidays",
        lambda start_date, end_date: {date(2026, 12, 8)},
    )

    result = calculate_working_days(
        date(2026, 12, 7),
        date(2026, 12, 11),
    )

    assert result == 4


def test_saturday_and_sunday_return_zero(monkeypatch):
    monkeypatch.setattr(
        "app.services.working_day_service.get_active_holidays",
        lambda start_date, end_date: set(),
    )

    result = calculate_working_days(
        date(2026, 12, 5),
        date(2026, 12, 6),
    )

    assert result == 0


def test_end_date_before_start_date_raises_error():
    with pytest.raises(ValueError, match="End date cannot be before start date"):
        calculate_working_days(
            date(2026, 12, 10),
            date(2026, 12, 7),
        )
