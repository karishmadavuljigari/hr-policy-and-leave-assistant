
from datetime import date, timedelta

from app.services.database_service import get_database_connection


def get_active_holidays(start_date: date, end_date: date) -> set[date]:
    """
    Retrieve active organisation holidays within the requested date range.
    """

    connection = get_database_connection()

    try:
        with connection.cursor() as cursor:
            cursor.execute(
                """
                SELECT holiday_date
                FROM organization_holidays
                WHERE holiday_date BETWEEN %s AND %s
                  AND is_active = TRUE
                """,
                (start_date, end_date),
            )

            rows = cursor.fetchall()

        return {row[0] for row in rows}

    finally:
        connection.close()


def calculate_working_days(start_date: date, end_date: date) -> int:
    """
    Count working days inclusively, excluding weekends and active holidays.
    """

    if end_date < start_date:
        raise ValueError("End date cannot be before start date.")

    holidays = get_active_holidays(start_date, end_date)

    working_days = 0
    current_date = start_date

    while current_date <= end_date:
        is_weekday = current_date.weekday() < 5
        is_holiday = current_date in holidays

        if is_weekday and not is_holiday:
            working_days += 1

        current_date += timedelta(days=1)

    return working_days
