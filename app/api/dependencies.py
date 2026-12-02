
from fastapi import Depends, HTTPException, status
from fastapi.security import HTTPAuthorizationCredentials, HTTPBearer

from app.services.auth_service import verify_access_token
from app.services.database_service import get_database_connection

bearer_scheme = HTTPBearer(auto_error=False)

VALID_ROLES = {"employee", "manager", "hr_admin"}


def get_current_user(
    credentials: HTTPAuthorizationCredentials | None = Depends(bearer_scheme),
) -> dict:
    """Verify the JWT and return the current user's database identity."""

    if credentials is None:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Authentication required.",
            headers={"WWW-Authenticate": "Bearer"},
        )

    try:
        employee_id = verify_access_token(credentials.credentials)
    except ValueError as exc:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Invalid or expired access token.",
            headers={"WWW-Authenticate": "Bearer"},
        ) from exc

    query = """
        SELECT
            e.employee_id,
            e.full_name,
            r.role
        FROM employees AS e
        JOIN user_roles AS r
            ON r.user_id = e.employee_id
        WHERE e.employee_id = %s
          AND e.is_active = TRUE;
    """

    with get_database_connection() as conn:
        user = conn.execute(query, (employee_id,)).fetchone()

    if user is None:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="User account is inactive or unavailable.",
            headers={"WWW-Authenticate": "Bearer"},
        )

    if user[2] not in VALID_ROLES:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="User role is not authorized.",
        )

    return {
        "employee_id": user[0],
        "full_name": user[1],
        "role": user[2],
    }


def require_roles(*allowed_roles: str):
    """Create a dependency that permits only specified roles."""

    if not allowed_roles or not set(allowed_roles).issubset(VALID_ROLES):
        raise ValueError("One or more allowed roles are invalid.")

    def role_checker(
        current_user: dict = Depends(get_current_user),
    ) -> dict:
        if current_user["role"] not in allowed_roles:
            raise HTTPException(
                status_code=status.HTTP_403_FORBIDDEN,
                detail="You do not have permission to access this resource.",
            )
        return current_user

    return role_checker
