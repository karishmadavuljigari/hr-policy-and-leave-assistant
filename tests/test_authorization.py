
import pytest
from fastapi import Depends, FastAPI
from fastapi.testclient import TestClient

from app.api.dependencies import get_current_user, require_roles


def create_test_client(role: str) -> TestClient:
    """Create a test application with a simulated authenticated user."""

    test_app = FastAPI()

    test_app.dependency_overrides[get_current_user] = lambda: {
        "employee_id": "TEST001",
        "full_name": "Test User",
        "role": role,
    }

    @test_app.get("/employee")
    def employee_endpoint(
        user: dict = Depends(require_roles("employee", "manager", "hr_admin")),
    ):
        return {"message": "Employee access granted"}

    @test_app.get("/manager")
    def manager_endpoint(
        user: dict = Depends(require_roles("manager", "hr_admin")),
    ):
        return {"message": "Manager access granted"}

    @test_app.get("/hr")
    def hr_endpoint(
        user: dict = Depends(require_roles("hr_admin")),
    ):
        return {"message": "HR admin access granted"}

    return TestClient(test_app)


@pytest.mark.parametrize(
    ("role", "expected_statuses"),
    [
        ("employee", (200, 403, 403)),
        ("manager", (200, 200, 403)),
        ("hr_admin", (200, 200, 200)),
    ],
)
def test_role_permissions(role, expected_statuses):
    """Verify that each role receives only its permitted access."""

    client = create_test_client(role)

    endpoints = ["/employee", "/manager", "/hr"]

    for endpoint, expected_status in zip(
        endpoints, expected_statuses, strict=True
    ):
        response = client.get(endpoint)
        assert response.status_code == expected_status
