
from fastapi import APIRouter, Depends, HTTPException, status

from app.api.dependencies import get_current_user
from app.api.schemas import AskRequest, AskResponse, CitationResponse
from app.rag.retrieval_service import search_policy_chunks
from app.services.llm_service import answer_policy_question
from app.services.policy_topic_service import find_restricted_topic

router = APIRouter(prefix="/policies", tags=["HR Policies"])


@router.post("/ask", response_model=AskResponse)
def ask_policy_question(
    request: AskRequest,
    current_user: dict = Depends(get_current_user),
):
    """Answer an HR policy question using role-authorised policy sources."""

    try:
        # Identify known restricted topics before retrieving policy content.
        restricted_topic = find_restricted_topic(
            question=request.question,
            user_role=current_user["role"],
        )

        # Refuse access when an employee asks about a manager-only topic.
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
        )

        # Return the answer and its verified citations.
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

    except HTTPException:
        # Preserve intentional HTTP errors, including permission refusals.
        raise

    except ValueError as exc:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="The policy question could not be processed.",
        ) from exc

    except Exception as exc:
        # Keep internal database and provider errors out of API responses.
        raise HTTPException(
            status_code=status.HTTP_503_SERVICE_UNAVAILABLE,
            detail="The HR policy service is temporarily unavailable.",
        ) from exc
