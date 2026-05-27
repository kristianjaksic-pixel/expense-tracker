"""
Expense routes: the core CRUD entity.
Author: Krisitan Jaksic (25253283) — individual submission

Every operation is scoped to the authenticated user, so users only ever see and
modify their own expenses. Each create/update/delete is recorded as activity.
"""

from datetime import datetime, timezone

from bson import ObjectId
from bson.errors import InvalidId
from fastapi import APIRouter, Depends, HTTPException, Query, status

from ..database import expenses_collection, serialize
from ..dependencies import get_current_user
from ..models import ExpenseCreate, ExpenseOut, ExpenseUpdate
from ..services import log_activity

router = APIRouter(prefix="/expenses", tags=["expenses"])


def _to_object_id(expense_id: str) -> ObjectId:
    """Validate a path id, raising 404 (not 500) on a malformed id."""
    try:
        return ObjectId(expense_id)
    except (InvalidId, TypeError):
        raise HTTPException(status_code=404, detail="Expense not found")


@router.get("", response_model=list[ExpenseOut])
async def list_expenses(
    current_user: dict = Depends(get_current_user),
    q: str = Query(default="", description="Optional search across category/description"),
):
    """Return the current user's expenses, newest first.

    The frontend filters live as the user types for instant feedback; this `q`
    parameter also lets the search run server-side (case-insensitive regex)."""
    query: dict = {"user_id": current_user["id"]}
    if q:
        query["$or"] = [
            {"category": {"$regex": q, "$options": "i"}},
            {"description": {"$regex": q, "$options": "i"}},
        ]
    cursor = expenses_collection.find(query).sort("date", -1)
    return [serialize(doc) for doc in await cursor.to_list(length=1000)]


@router.post("", response_model=ExpenseOut, status_code=status.HTTP_201_CREATED)
async def create_expense(
    payload: ExpenseCreate, current_user: dict = Depends(get_current_user)
):
    """Create an expense owned by the current user."""
    doc = payload.model_dump()
    doc["user_id"] = current_user["id"]
    doc["created_at"] = datetime.now(timezone.utc)
    result = await expenses_collection.insert_one(doc)
    created = await expenses_collection.find_one({"_id": result.inserted_id})

    await log_activity(
        current_user["id"], current_user["username"],
        "create_expense", f"{payload.category}: {payload.amount}",
    )
    return serialize(created)


@router.get("/{expense_id}", response_model=ExpenseOut)
async def get_expense(expense_id: str, current_user: dict = Depends(get_current_user)):
    """Read a single expense (only if it belongs to the current user)."""
    doc = await expenses_collection.find_one(
        {"_id": _to_object_id(expense_id), "user_id": current_user["id"]}
    )
    if not doc:
        raise HTTPException(status_code=404, detail="Expense not found")
    return serialize(doc)


@router.put("/{expense_id}", response_model=ExpenseOut)
async def update_expense(
    expense_id: str,
    payload: ExpenseUpdate,
    current_user: dict = Depends(get_current_user),
):
    """Update an owned expense. Only the provided fields are changed."""
    updates = {k: v for k, v in payload.model_dump().items() if v is not None}
    if not updates:
        raise HTTPException(status_code=400, detail="No fields to update")

    doc = await expenses_collection.find_one_and_update(
        {"_id": _to_object_id(expense_id), "user_id": current_user["id"]},
        {"$set": updates},
        return_document=True,  # return the document AFTER the update
    )
    if not doc:
        raise HTTPException(status_code=404, detail="Expense not found")

    await log_activity(
        current_user["id"], current_user["username"],
        "update_expense", f"Updated expense {expense_id}",
    )
    return serialize(doc)


@router.delete("/{expense_id}", status_code=status.HTTP_204_NO_CONTENT)
async def delete_expense(expense_id: str, current_user: dict = Depends(get_current_user)):
    """Delete an owned expense."""
    result = await expenses_collection.delete_one(
        {"_id": _to_object_id(expense_id), "user_id": current_user["id"]}
    )
    if result.deleted_count == 0:
        raise HTTPException(status_code=404, detail="Expense not found")

    await log_activity(
        current_user["id"], current_user["username"],
        "delete_expense", f"Deleted expense {expense_id}",
    )
    # 204 No Content: a successful delete returns an empty body.
