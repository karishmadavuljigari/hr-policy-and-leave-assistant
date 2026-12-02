
from fastapi import APIRouter, Depends, HTTPException, status

from app.api.dependencies import get_current_user
from app.api.schemas import LoginRequest, LoginResponse
from app.services.login_service import authenticate_user

router = APIRouter(prefix="/auth", tags=["Authentication"])


@router.post("/login", response_model=LoginResponse)
def login(request: LoginRequest):
    """Authenticate an employee and return a signed access token."""

    result = authenticate_user(
        employee_id=request.employee_id,
        password=request.password,
    )

    if result is None:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Invalid employee ID or password.",
        )

    return result


@router.get("/me")
def get_my_profile(
    current_user: dict = Depends(get_current_user),
):
    """Return the identity of the currently authenticated employee."""

    return current_user
