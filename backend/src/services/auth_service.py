"""
Authentication Service - Session Token Management

Handles session creation, validation, and user authentication.
All memory is strictly user-scoped per Constitution XI.
"""

from datetime import datetime, timedelta, timezone
from typing import Optional

from jose import jwt
from passlib.context import CryptContext

from src.config import settings

# Password hashing context
pwd_context = CryptContext(schemes=["bcrypt"], deprecated="auto")


class AuthService:
    """
    Service for authentication operations.

    Responsibilities:
    - Create session tokens
    - Validate credentials
    - Manage session lifecycle
    """

    def __init__(self):
        self.secret_key = settings.auth_secret_key
        self.algorithm = settings.auth_algorithm
        self.token_expire_minutes = settings.auth_access_token_expire_minutes

    def create_session_token(
        self,
        user_id: str,
        email: str,
        expires_delta: Optional[timedelta] = None,
    ) -> str:
        """
        Create a new session token for an authenticated user.

        Args:
            user_id: Unique user identifier
            email: User's email address
            expires_delta: Optional custom expiration time

        Returns:
            JWT session token string
        """
        if expires_delta is None:
            expires_delta = timedelta(minutes=self.token_expire_minutes)

        expire = datetime.now(timezone.utc) + expires_delta

        payload = {
            "sub": user_id,
            "email": email,
            "exp": expire,
            "iat": datetime.now(timezone.utc),
            "type": "session",
        }

        token = jwt.encode(payload, self.secret_key, algorithm=self.algorithm)
        return token

    def verify_password(self, plain_password: str, hashed_password: str) -> bool:
        """Verify a password against its hash."""
        return pwd_context.verify(plain_password, hashed_password)

    def hash_password(self, password: str) -> str:
        """Hash a password for storage."""
        return pwd_context.hash(password)

    def decode_token(self, token: str) -> Optional[dict]:
        """
        Decode and validate a session token.

        Returns None if invalid or expired.
        """
        try:
            payload = jwt.decode(token, self.secret_key, algorithms=[self.algorithm])

            # Verify token type
            if payload.get("type") != "session":
                return None

            return payload
        except Exception:
            return None

    def get_token_expiry(self, token: str) -> Optional[datetime]:
        """Get the expiration time of a token."""
        payload = self.decode_token(token)
        if not payload:
            return None

        exp = payload.get("exp")
        if exp:
            return datetime.fromtimestamp(exp, tz=timezone.utc)
        return None

    def is_token_valid(self, token: str) -> bool:
        """Check if a token is valid and not expired."""
        payload = self.decode_token(token)
        if not payload:
            return False

        exp = payload.get("exp")
        if not exp:
            return False

        expiry = datetime.fromtimestamp(exp, tz=timezone.utc)
        return datetime.now(timezone.utc) < expiry


# Singleton instance
auth_service = AuthService()


def get_auth_service() -> AuthService:
    """Get the auth service instance."""
    return auth_service
