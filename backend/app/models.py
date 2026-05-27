"""
Pydantic models define the shape of data going in and out of the API.
Author: Krisitan Jaksic (25253283) — individual submission

Separate "Create"/"Update" (input) and "Out" (output) models keep internal
fields (like password hashes) from ever being returned to clients, and give us
automatic request validation for free.
"""

from datetime import datetime
from typing import Optional

from pydantic import BaseModel, EmailStr, Field


# --------------------------- Users / Auth ---------------------------
class UserCreate(BaseModel):
    username: str = Field(min_length=3, max_length=30)
    email: EmailStr
    password: str = Field(min_length=6, max_length=128)


class UserOut(BaseModel):
    id: str
    username: str
    email: EmailStr
    role: str
    created_at: datetime


class RoleUpdate(BaseModel):
    # Restrict role values so the API can never be set to an unknown role.
    role: str = Field(pattern="^(user|admin)$")


class Token(BaseModel):
    access_token: str
    token_type: str = "bearer"
    user: UserOut


# ----------------------------- Expenses -----------------------------
class ExpenseCreate(BaseModel):
    amount: float = Field(gt=0, description="Expense amount, must be positive")
    category: str = Field(min_length=1, max_length=40)
    description: str = Field(default="", max_length=200)
    date: str = Field(description="Date of the expense, ISO format YYYY-MM-DD")


class ExpenseUpdate(BaseModel):
    # All fields optional so the client can send a partial update (PATCH-like).
    amount: Optional[float] = Field(default=None, gt=0)
    category: Optional[str] = Field(default=None, min_length=1, max_length=40)
    description: Optional[str] = Field(default=None, max_length=200)
    date: Optional[str] = None


class ExpenseOut(BaseModel):
    id: str
    user_id: str
    amount: float
    category: str
    description: str
    date: str
    created_at: datetime


# --------------------------- User activity --------------------------
class ActivityOut(BaseModel):
    id: str
    user_id: str
    username: str
    action: str
    detail: str
    timestamp: datetime
