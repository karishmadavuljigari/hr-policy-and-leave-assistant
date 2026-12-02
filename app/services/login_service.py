
from app.services.auth_service import create_access_token
from app.services.database_service import get_database_connection
from app.services.password_service import verify_password


def authenticate_user(employee_id: str, password: str) -> dict | None:
    """Verify login credentials and return a signed access token."""

    if not employee_id or not password:
        return None

    query = """
        SELECT
            e.employee_id,
            e.full_name,
            r.role,
            c.password_hash
        FROM employees AS e
        JOIN user_roles AS r
            ON r.user_id = e.employee_id
        JOIN user_credentials AS c
            ON c.employee_id = e.employee_id
        WHERE e.employee_id = %s
          AND e.is_active = TRUE;
    """

    with get_database_connection() as conn:
        user = conn.execute(query, (employee_id,)).fetchone()

    if user is None:
        return None

    if not verify_password(password, user[3]):
        return None

    access_token = create_access_token(user[0])

    return {
        "access_token": access_token,
        "token_type": "bearer",
        "employee_id": user[0],
        "full_name": user[1],
        "role": user[2],
    }
