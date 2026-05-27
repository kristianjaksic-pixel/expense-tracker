"""
Authentication routes: register, login, logout, and "who am I".
Author: Krisitan Jaksic (25253283) — individual submission

Login follows the OAuth2 password flow so it works out-of-the-box with the
interactive Swagger UI at /docs (handy when demonstrating the project).
"""

from datetime import datetime, timezone

from fastapi import APIRouter, Depends, HTTPException, status
from fastapi.security import OAuth2PasswordRequestForm

from ..database import serialize, users_collection
from ..dependencies import get_current_user
from ..models import Token, UserCreate, UserOut
from ..security import create_access_token, hash_password, verify_password
from ..services import log_activity

router = APIRouter(prefix="/auth", tags=["auth"])


@router.post("/register", response_model=UserOut, status_code=status.HTTP_201_CREATED)
async def register(payload: UserCreate):
    """Create a new (non-admin) account. Usernames and emails must be unique."""
    existing = await users_collection.find_one(
        {"$or": [{"username": payload.username}, {"email": payload.email}]}
    )
    if existing:
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail="Username or email already registered",
        )

    user_doc = {
        "username": payload.username,
        "email": payload.email,
        "password_hash": hash_password(payload.password),  # never store plain text
        "role": "user",
        "created_at": datetime.now(timezone.utc),
    }
    result = await users_collection.insert_one(user_doc)
    created = await users_collection.find_one({"_id": result.inserted_id})
    return serialize(created)


@router.post("/login", response_model=Token)
async def login(form_data: OAuth2PasswordRequestForm = Depends()):
    """Validate credentials and return a signed JWT plus the user's public profile."""
    user = await users_collection.find_one({"username": form_data.username})
    if not user or not verify_password(form_data.password, user["password_hash"]):
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Incorrect username or password",
            headers={"WWW-Authenticate": "Bearer"},
        )

    user = serialize(user)
    token = create_access_token(user_id=user["id"], role=user["role"])
    await log_activity(user["id"], user["username"], "login", "User logged in")
    return Token(access_token=token, user=UserOut(**user))


@router.post("/logout")
async def logout(current_user: dict = Depends(get_current_user)):
    """Record a logout. With stateless JWTs the client also discards its token."""
    await log_activity(
        current_user["id"], current_user["username"], "logout", "User logged out"
    )
    return {"message": "Logged out"}


@router.get("/me", response_model=UserOut)
async def me(current_user: dict = Depends(get_current_user)):
    """Return the currently authenticated user's profile."""
    return current_user
