import logging

from fastapi import APIRouter, Depends, HTTPException, status

from app.api.dependencies import get_current_user
from app.api.schemas import AskRequest, AskResponse, CitationResponse
from app.rag.retrieval_service import search_policy_chunks
from app.services.llm_service import answer_policy_question
from app.services.policy_topic_service import find_restricted_topic
from app.staff_access.message_screening import validate_chat_message
from app.staff_access.service import (
    StaffAccessDeniedError,
    get_staff_eligibility,
    validate_staff_eligibility,
)

logger = logging.getLogger(__name__)

router = APIRouter(prefix="/policies", tags=["HR Policies"])


@router.post("/ask", response_model=AskResponse)
def ask_policy_question(
    request: AskRequest,
    current_user: dict = Depends(get_current_user),
):
    """Answer an HR policy question using role-authorised policy sources."""

    try:
        # Verify staff eligibility before processing the question.
        staff = get_staff_eligibility(current_user["employee_id"])
        validate_staff_eligibility(staff)

        # Block detectable customer-sensitive information.
        validate_chat_message(request.question)

        # Identify known restricted topics before retrieving policy content.
        restricted_topic = find_restricted_topic(
            question=request.question,
            user_role=current_user["role"],
        )

        if restricted_topic is not None:
            raise HTTPException(
                status_code=status.HTTP_403_FORBIDDEN,
                detail="You do not have permission to access information on this topic.",
            )

        # Retrieve only policies this authenticated user's role can access.
        policy_chunks = search_policy_chunks(
            question=request.question,
            user_role=current_user["role"],
        )

        # Generate an answer using only the retrieved policy information.
        answer = answer_policy_question(
            question=request.question,
            policy_chunks=policy_chunks,
            employee_id=current_user["employee_id"],
        )

        return AskResponse(
            answer=answer.answer,
            found=answer.found,
            citations=[
                CitationResponse(
                    document_id=citation.document_id,
                    section=citation.section,
                )
                for citation in answer.citations
            ],
        )

    except StaffAccessDeniedError as exc:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail=str(exc),
        ) from exc

    except HTTPException:
        raise

    except ValueError as exc:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="The policy question could not be processed.",
        ) from exc

    except Exception:  # noqa: BLE001 — sanitize unexpected API errors
        logger.error(
            "Unexpected error while processing HR policy question."
        )
        raise HTTPException(
            status_code=status.HTTP_503_SERVICE_UNAVAILABLE,
            detail="The HR policy service is temporarily unavailable.",
        ) from None