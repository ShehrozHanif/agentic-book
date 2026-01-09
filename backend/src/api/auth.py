"""
Authentication API Endpoints

Provides authentication status and session management.
Per api-contracts.yaml: /api/v1/auth/status
"""

from typing import Optional

from fastapi import APIRouter, Depends, Response

from src.middleware.auth import AuthenticatedUser, get_current_user
from src.schemas.auth import AuthStatusResponse, LoginRequest, LoginResponse
from src.services.auth_service import auth_service

router = APIRouter(prefix="/auth", tags=["Auth"])


@router.get("/status", response_model=AuthStatusResponse)
async def get_auth_status(
    user: Optional[AuthenticatedUser] = Depends(get_current_user),
) -> AuthStatusResponse:
    """
    Check authentication status.

    This endpoint does not require authentication (per api-contracts.yaml).
    Returns current auth state for frontend gating.

    Returns:
        AuthStatusResponse with authenticated flag and user_id if authenticated
    """
    if user is None:
        return AuthStatusResponse(authenticated=False, user_id=None)

    return AuthStatusResponse(authenticated=True, user_id=user.user_id)


@router.post("/login", response_model=LoginResponse)
async def login(
    response: Response,
    request: LoginRequest,
) -> LoginResponse:
    """
    Authenticate user and create session.

    For hackathon demo purposes, this uses simplified authentication.
    In production, integrate with proper identity provider.

    Sets session_token cookie on successful authentication.
    """
    # Demo authentication - in production, verify against user store
    # For hackathon, accept any email with password "demo"
    if request.password != "demo":
        return LoginResponse(
            success=False,
            message="Invalid credentials",
            user_id=None,
        )

    # Generate user_id from email (demo purposes)
    user_id = f"usr_{hash(request.email) % 100000:05d}"

    # Create session token
    token = auth_service.create_session_token(
        user_id=user_id,
        email=request.email,
    )

    # Set session cookie
    response.set_cookie(
        key="session_token",
        value=token,
        httponly=True,
        secure=False,  # Set to True in production with HTTPS
        samesite="lax",
        max_age=3600,  # 1 hour
    )

    return LoginResponse(
        success=True,
        message="Authentication successful",
        user_id=user_id,
    )


@router.post("/logout")
async def logout(response: Response) -> dict:
    """
    End user session.

    Clears the session cookie.
    """
    response.delete_cookie(key="session_token")
    return {"success": True, "message": "Logged out successfully"}
