"""
Chat Schemas

Request/Response schemas for chat endpoints.
Per api-contracts.yaml: ChatRequest, ChatResponse schemas.
"""

from typing import Optional

from pydantic import BaseModel, Field


class ChatRequest(BaseModel):
    """
    Request for POST /api/v1/chat

    Per api-contracts.yaml: ChatRequest schema.
    """

    message: str = Field(..., description="User's question or request")
    highlighted_text: Optional[str] = Field(
        None, description="Selected text from book (if any)"
    )
    chapter_id: Optional[str] = Field(None, description="Current chapter context")

    class Config:
        json_schema_extra = {
            "example": {
                "message": "What does this paragraph mean?",
                "highlighted_text": "The fundamental unit is the artificial neuron...",
                "chapter_id": "chapter_004",
            }
        }


class ChatMetadata(BaseModel):
    """Metadata for chat response."""

    context_type: str = Field(..., description="highlighted, chapter, or none")
    confidence: float = Field(..., ge=0.0, le=1.0, description="Classification confidence")
    agent_used: str = Field(..., description="Which agent generated response")
    processing_time_ms: Optional[float] = None


class ChatResponse(BaseModel):
    """
    Response for POST /api/v1/chat

    Per api-contracts.yaml: ChatResponse schema.
    """

    response: str = Field(..., description="Tutor's response")
    intent: str = Field(
        ...,
        description="Classified intent: summary, definition, explanation, qa, out_of_scope, refusal",
    )
    metadata: ChatMetadata

    class Config:
        json_schema_extra = {
            "example": {
                "response": "The highlighted passage describes the artificial neuron...",
                "intent": "explanation",
                "metadata": {
                    "context_type": "highlighted",
                    "confidence": 0.91,
                    "agent_used": "tutor",
                    "processing_time_ms": 2300,
                },
            }
        }


class ChatRefusalResponse(BaseModel):
    """
    Refusal response for chat endpoint.

    Per api-contracts.yaml: RefusalResponse schema.
    """

    response: str = Field(..., description="Refusal message")
    intent: str = Field(..., description="out_of_scope or refusal")
    reason: str = Field(..., description="Why the request was refused")
    metadata: Optional[ChatMetadata] = None

    class Config:
        json_schema_extra = {
            "example": {
                "response": "I cannot answer this question as it is outside the scope of this textbook.",
                "intent": "out_of_scope",
                "reason": "Question not related to book content",
            }
        }
