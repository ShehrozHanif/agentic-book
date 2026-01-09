"""
Authentication Schemas

Request/Response models for authentication endpoints.
"""

from typing import Optional

from pydantic import BaseModel, EmailStr


class AuthStatusResponse(BaseModel):
    """Response for GET /api/v1/auth/status"""

    authenticated: bool
    user_id: Optional[str] = None


class LoginRequest(BaseModel):
    """Request for POST /api/v1/auth/login"""

    email: EmailStr
    password: str


class LoginResponse(BaseModel):
    """Response for POST /api/v1/auth/login"""

    success: bool
    message: str
    user_id: Optional[str] = None


class AuthRequired(BaseModel):
    """Error response when authentication is required"""

    error: str = "auth_required"
    message: str = "Authentication required to access chatbot"
