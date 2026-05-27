"""
Reusable FastAPI dependencies for authentication and authorisation.
Author: Krisitan Jaksic (25253283) — individual submission

`get_current_user` turns a bearer token into the authenticated user document.
`require_admin` builds on it to gate admin-only endpoints (role-based access
control). Endpoints simply declare these as dependencies, e.g.:

    @router.get("/users")
    async def list_users(admin = Depends(require_admin)): ...
"""

from bson import ObjectId
from bson.errors import InvalidId
from fastapi import Depends, HTTPException, status
from fastapi.security import OAuth2PasswordBearer

from .database import serialize, users_collection
from .security import decode_access_token

# tokenUrl points clients (and the Swagger UI) at the login endpoint.
oauth2_scheme = OAuth2PasswordBearer(tokenUrl="auth/login")


async def get_current_user(token: str = Depends(oauth2_scheme)) -> dict:
    """Decode the JWT, then load and return the matching user document."""
    credentials_error = HTTPException(
        status_code=status.HTTP_401_UNAUTHORIZED,
        detail="Could not validate credentials",
        headers={"WWW-Authenticate": "Bearer"},
    )

    payload = decode_access_token(token)
    if payload is None or "sub" not in payload:
        raise credentials_error

    try:
        user_id = ObjectId(payload["sub"])
    except (InvalidId, TypeError):
        raise credentials_error

    user = await users_collection.find_one({"_id": user_id})
    if user is None:
        raise credentials_error

    return serialize(user)


async def require_admin(current_user: dict = Depends(get_current_user)) -> dict:
    """Allow the request only if the authenticated user is an admin."""
    if current_user.get("role") != "admin":
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Admin privileges required",
        )
    return current_user
