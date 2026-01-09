"""
Authentication Middleware - Constitution V (Hard Gate)

This middleware enforces authentication requirements for all chatbot endpoints.
No authentication = No routing = No agents.

Per Constitution V: "This layer is a hard gate and executes before orchestration."
"""

from datetime import datetime, timezone
from typing import Optional

from fastapi import Depends, HTTPException, Request, status
from fastapi.security import APIKeyCookie
from jose import JWTError, jwt

from src.config import settings

# Cookie-based session authentication
cookie_scheme = APIKeyCookie(name="session_token", auto_error=False)


class AuthenticationError(HTTPException):
    """Raised when authentication fails."""

    def __init__(self, detail: str = "Authentication required to access chatbot"):
        super().__init__(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail={"error": "auth_required", "message": detail},
            headers={"WWW-Authenticate": "Bearer"},
        )


class AuthenticatedUser:
    """Represents an authenticated user session."""

    def __init__(self, user_id: str, email: str, expires_at: datetime):
        self.user_id = user_id
        self.email = email
        self.expires_at = expires_at
        self.authenticated = True

    @property
    def is_expired(self) -> bool:
        """Check if the session has expired."""
        return datetime.now(timezone.utc) > self.expires_at


def decode_session_token(token: str) -> Optional[dict]:
    """
    Decode and validate a session token.

    Returns None if token is invalid or expired.
    """
    try:
        payload = jwt.decode(
            token,
            settings.auth_secret_key,
            algorithms=[settings.auth_algorithm],
        )
        return payload
    except JWTError:
        return None


async def get_current_user(
    request: Request,
    session_token: Optional[str] = Depends(cookie_scheme),
) -> Optional[AuthenticatedUser]:
    """
    Extract and validate the current user from session token.

    Returns None if no valid session exists (does not raise error).
    Use require_auth for endpoints that must be authenticated.
    """
    if not session_token:
        return None

    payload = decode_session_token(session_token)
    if not payload:
        return None

    # Extract user data from token
    user_id = payload.get("sub")
    email = payload.get("email")
    exp = payload.get("exp")

    if not all([user_id, email, exp]):
        return None

    # Create authenticated user
    expires_at = datetime.fromtimestamp(exp, tz=timezone.utc)
    user = AuthenticatedUser(user_id=user_id, email=email, expires_at=expires_at)

    # Check expiration
    if user.is_expired:
        return None

    # Store user in request state for downstream access
    request.state.user = user
    return user


async def require_auth(
    user: Optional[AuthenticatedUser] = Depends(get_current_user),
) -> AuthenticatedUser:
    """
    Dependency that requires authentication.

    Use this for all chatbot endpoints per Constitution V.
    Raises AuthenticationError if not authenticated.
    """
    if user is None:
        raise AuthenticationError()
    return user


async def get_optional_user(
    user: Optional[AuthenticatedUser] = Depends(get_current_user),
) -> Optional[AuthenticatedUser]:
    """
    Dependency that allows optional authentication.

    Use this for endpoints that work with or without auth (e.g., book content viewing).
    """
    return user


# Auth gate decorator for clarity
def auth_required(func):
    """
    Decorator to mark endpoints as requiring authentication.

    This is a documentation decorator - actual enforcement is via require_auth dependency.
    """
    func._requires_auth = True
    return func
