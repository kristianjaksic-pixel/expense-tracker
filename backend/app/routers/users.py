"""
Admin-only user management routes.
Author: Krisitan Jaksic (25253283) — individual submission

These satisfy the brief's requirement that "an admin can manage all user
accounts and view their activities". Every route here depends on
`require_admin`, so non-admins receive a 403.
"""

from bson import ObjectId
from bson.errors import InvalidId
from fastapi import APIRouter, Depends, HTTPException, status

from ..database import expenses_collection, serialize, users_collection
from ..dependencies import require_admin
from ..models import ExpenseOut, RoleUpdate, UserOut

router = APIRouter(prefix="/users", tags=["admin: users"])


def _to_object_id(user_id: str) -> ObjectId:
    try:
        return ObjectId(user_id)
    except (InvalidId, TypeError):
        raise HTTPException(status_code=404, detail="User not found")


@router.get("", response_model=list[UserOut])
async def list_users(admin: dict = Depends(require_admin)):
    """List every account (admin view)."""
    cursor = users_collection.find().sort("created_at", -1)
    return [serialize(doc) for doc in await cursor.to_list(length=1000)]


@router.patch("/{user_id}/role", response_model=UserOut)
async def update_role(
    user_id: str, payload: RoleUpdate, admin: dict = Depends(require_admin)
):
    """Promote or demote a user between 'user' and 'admin'."""
    doc = await users_collection.find_one_and_update(
        {"_id": _to_object_id(user_id)},
        {"$set": {"role": payload.role}},
        return_document=True,
    )
    if not doc:
        raise HTTPException(status_code=404, detail="User not found")
    return serialize(doc)


@router.get("/{user_id}/expenses", response_model=list[ExpenseOut])
async def user_expenses(user_id: str, admin: dict = Depends(require_admin)):
    """Let an admin inspect any user's expenses."""
    cursor = expenses_collection.find({"user_id": user_id}).sort("date", -1)
    return [serialize(doc) for doc in await cursor.to_list(length=1000)]


@router.delete("/{user_id}", status_code=status.HTTP_204_NO_CONTENT)
async def delete_user(user_id: str, admin: dict = Depends(require_admin)):
    """Delete an account and its expenses. Admins cannot delete themselves."""
    if user_id == admin["id"]:
        raise HTTPException(status_code=400, detail="You cannot delete your own account")

    object_id = _to_object_id(user_id)
    result = await users_collection.delete_one({"_id": object_id})
    if result.deleted_count == 0:
        raise HTTPException(status_code=404, detail="User not found")

    # Clean up the user's expenses so no orphaned records remain.
    await expenses_collection.delete_many({"user_id": user_id})
