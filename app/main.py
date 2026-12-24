
from fastapi import FastAPI

from app.api.agent_routes import router as agent_router
from app.api.auth_routes import router as auth_router
from app.api.leave_routes import router as leave_router
from app.api.policy_routes import router as policy_router
from app.api.schemas import HealthResponse
from app.telemetry import configure_tracing

app = FastAPI(
    title="HR Policy and Leave Assistant",
    description=(
        "An AI-powered assistant for HR policy questions "
        "and employee leave management."
    ),
    version="1.0.0",
)

# Configure OpenTelemetry tracing.
configure_tracing(app)

# Register the authentication endpoints.
app.include_router(auth_router)

# Register the role-protected HR policy endpoints.
app.include_router(policy_router)

# Register the authenticated leave-management endpoints.
app.include_router(leave_router)

# Register the AI agent endpoints.
app.include_router(agent_router)


@app.get("/health", response_model=HealthResponse)
def health_check():
    """Check whether the API application is running."""

    return {
        "status": "healthy",
        "service": "HR Policy and Leave Assistant",
    }
