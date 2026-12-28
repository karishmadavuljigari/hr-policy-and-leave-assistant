
"""API endpoint for the HR assistant agent."""

from fastapi import APIRouter, Depends, HTTPException
from pydantic import BaseModel, Field

from app.agent.agent_service import (
    AgentAccessDeniedError,
    execute_agent,
)
from app.api.dependencies import get_current_user
from app.staff_access.message_screening import validate_chat_message
from app.staff_access.service import (
    StaffAccessDeniedError,
    validate_staff_eligibility,
)

router = APIRouter(prefix="/agent", tags=["HR Assistant Agent"])


class AgentChatRequest(BaseModel):
    message: str = Field(min_length=1, max_length=2000)


class AgentCitationResponse(BaseModel):
    document_id: str
    section: str


class AgentChatResponse(BaseModel):
    message: str
    citations: list[AgentCitationResponse] = Field(default_factory=list)
    found: bool | None = None


@router.post("/chat", response_model=AgentChatResponse)
def chat_with_agent(
    request: AgentChatRequest,
    current_user: dict = Depends(get_current_user),
):
    try:
        validate_staff_eligibility(None)
        validate_chat_message(request.message)
        response = execute_agent(
            message=request.message,
            current_user=current_user,
        )

        return AgentChatResponse(
            message=response["message"],
            citations=response["citations"],
            found=response["found"],
        )
    except StaffAccessDeniedError as exc:
        raise HTTPException(status_code=403, detail=str(exc)) from exc
    except AgentAccessDeniedError as exc:
        raise HTTPException(status_code=403, detail=str(exc)) from exc

    except ValueError as exc:
        raise HTTPException(status_code=400, detail=str(exc)) from exc

    except Exception:  # noqa: BLE001 — sanitize unexpected API errors
        raise HTTPException(
            status_code=503,
            detail="The assistant is temporarily unavailable.",
        ) from None
