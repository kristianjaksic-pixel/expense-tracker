"""
Security helpers: password hashing and JSON Web Token (JWT) handling.
Author: Krisitan Jaksic (25253283) — individual submission

- Passwords are never stored in plain text. We hash them with bcrypt via passlib.
- Authentication uses stateless JWTs signed with our secret key. The token
  payload carries the user id (`sub`) and role so the API can authorise
  requests without a database lookup on every call.
"""

from datetime import datetime, timedelta, timezone

from jose import JWTError, jwt
from passlib.context import CryptContext

from .config import settings

# bcrypt is a deliberately slow, salted hashing algorithm well suited to passwords.
pwd_context = CryptContext(schemes=["bcrypt"], deprecated="auto")


def hash_password(plain_password: str) -> str:
    """Return a salted bcrypt hash for the given plain-text password."""
    return pwd_context.hash(plain_password)


def verify_password(plain_password: str, hashed_password: str) -> bool:
    """Check a plain-text password against a stored bcrypt hash."""
    return pwd_context.verify(plain_password, hashed_password)


def create_access_token(user_id: str, role: str) -> str:
    """Create a signed JWT for the given user.

    `sub` (subject) holds the user id; `role` is included so role-based access
    control can be enforced from the token alone.
    """
    expire = datetime.now(timezone.utc) + timedelta(
        minutes=settings.access_token_expire_minutes
    )
    payload = {"sub": user_id, "role": role, "exp": expire}
    return jwt.encode(payload, settings.jwt_secret, algorithm=settings.jwt_algorithm)


def decode_access_token(token: str) -> dict | None:
    """Decode and validate a JWT. Returns the payload, or None if invalid/expired."""
    try:
        return jwt.decode(
            token, settings.jwt_secret, algorithms=[settings.jwt_algorithm]
        )
    except JWTError:
        return None
