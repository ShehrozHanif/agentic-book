"""
Chat API Endpoints - FR-001, FR-003

Primary endpoint for all chatbot interactions.
Requires authentication (Constitution V).
Router classifies intent before response (Constitution VIII).
"""

import logging
import uuid
from typing import Optional

from fastapi import APIRouter, Depends, HTTPException, status

from src.agents.auth_policy import auth_policy_agent
from src.agents.orchestrator import orchestrator
from src.agents.rag import rag_agent
from src.agents.tutor import tutor_agent
from src.middleware.auth import AuthenticatedUser, require_auth
from src.models.highlighted_text import is_context_sufficient
from src.schemas.chat import ChatMetadata, ChatRefusalResponse, ChatRequest, ChatResponse
from src.services.book_loader import book_loader

logger = logging.getLogger(__name__)

router = APIRouter(prefix="/chat", tags=["Chat"])

# Initialize orchestrator with agents
orchestrator.set_tutor_agent(tutor_agent)
orchestrator.set_rag_agent(rag_agent)
orchestrator.set_auth_policy_agent(auth_policy_agent)


@router.post(
    "",
    response_model=ChatResponse | ChatRefusalResponse,
    responses={
        401: {"description": "Authentication required"},
        400: {"description": "Invalid request"},
    },
)
async def send_chat_message(
    request: ChatRequest,
    user: AuthenticatedUser = Depends(require_auth),
) -> ChatResponse | ChatRefusalResponse:
    """
    Send a chat message to the AI tutor.

    Requires authentication (FR-001, FR-002).
    Router classifies intent before generating response (FR-003).

    **Context Precedence (Constitution IX)**:
    - If highlighted_text is provided, response is constrained to that text only
    - If only chapter_id is provided, response uses chapter context
    - If neither, searches across book

    **Supported Intents**:
    - summary: Chapter/section summary
    - definition: Term definition
    - explanation: Concept explanation
    - qa: General Q&A
    - out_of_scope: Refused (outside book)
    - insufficient_context: Refused (highlighted text too brief)
    """
    logger.info(
        f"Chat request from user {user.user_id}: "
        f"message='{request.message[:50]}...', "
        f"has_highlight={request.highlighted_text is not None}, "
        f"chapter={request.chapter_id}"
    )

    # Get user preferences (default for now)
    learning_depth = "beginner"  # TODO: Load from user preferences

    # Get chapter title if chapter_id provided
    chapter_title = None
    if request.chapter_id:
        chapter = book_loader.get_chapter(request.chapter_id)
        if chapter:
            chapter_title = chapter.title

    # Process through orchestrator
    try:
        response = await orchestrator.handle_request(
            user=user,
            message=request.message,
            chapter_id=request.chapter_id,
            chapter_title=chapter_title,
            highlighted_text=request.highlighted_text,
            learning_depth=learning_depth,
        )

        # Build metadata
        metadata = ChatMetadata(
            context_type=response.context_type or "none",
            confidence=response.confidence,
            agent_used=response.agent_name,
            processing_time_ms=response.processing_time_ms,
        )

        # Return refusal response if applicable
        if response.is_refusal:
            return ChatRefusalResponse(
                response=response.content,
                intent=response.intent_type or "refusal",
                reason=response.refusal_reason or "policy",
                metadata=metadata,
            )

        # Return normal response
        return ChatResponse(
            response=response.content,
            intent=response.intent_type or "qa",
            metadata=metadata,
        )

    except Exception as e:
        logger.error(f"Chat processing error: {e}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail={"error": "processing_error", "message": "Failed to process chat message"},
        )


@router.get("/context-check")
async def check_context_sufficiency(
    highlighted_text: str,
    user: AuthenticatedUser = Depends(require_auth),
) -> dict:
    """
    Check if highlighted text provides sufficient context.

    Utility endpoint for frontend to validate before sending.
    """
    is_sufficient, reason = is_context_sufficient(highlighted_text)

    return {
        "is_sufficient": is_sufficient,
        "reason": reason,
        "character_count": len(highlighted_text),
        "word_count": len(highlighted_text.split()),
        "recommendations": [] if is_sufficient else [
            "Highlight a larger passage",
            "Include complete sentences",
            "Or ask a chapter-level question without highlighting",
        ],
    }
