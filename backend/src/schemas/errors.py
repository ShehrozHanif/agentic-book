"""
Error Response Schemas

Base error schemas for API responses.
Per api-contracts.yaml: Error and AuthRequired schemas.
"""

from typing import Optional

from pydantic import BaseModel


class ErrorResponse(BaseModel):
    """
    Generic error response.

    Per api-contracts.yaml: Error schema.
    """

    error: str
    message: str
    details: Optional[dict] = None

    class Config:
        json_schema_extra = {
            "example": {
                "error": "validation_error",
                "message": "Invalid request parameters",
                "details": {"field": "chapter_id", "issue": "not found"},
            }
        }


class AuthRequiredResponse(BaseModel):
    """
    Authentication required error response.

    Per api-contracts.yaml: AuthRequired schema.
    """

    error: str = "auth_required"
    message: str = "Authentication required to access chatbot"

    class Config:
        json_schema_extra = {
            "example": {
                "error": "auth_required",
                "message": "Authentication required to access chatbot",
            }
        }


class NotFoundResponse(BaseModel):
    """Resource not found response."""

    error: str = "not_found"
    message: str
    resource_type: Optional[str] = None
    resource_id: Optional[str] = None


class ValidationErrorResponse(BaseModel):
    """Validation error response."""

    error: str = "validation_error"
    message: str = "Request validation failed"
    errors: list[dict] = []


class RefusalResponse(BaseModel):
    """
    Refusal response for out-of-scope or policy violations.

    Per api-contracts.yaml: RefusalResponse schema.
    """

    response: str
    intent: str  # "out_of_scope" or "refusal"
    reason: str

    class Config:
        json_schema_extra = {
            "example": {
                "response": "I cannot answer this question as it is outside the scope of this textbook.",
                "intent": "out_of_scope",
                "reason": "Question not related to book content",
            }
        }
