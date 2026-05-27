"""
Admin-only activity log routes.
Author: Krisitan Jaksic (25253283) — individual submission

Exposes the user_activity collection so admins can audit logins, logouts, and
CRUD operations across all users.
"""

from fastapi import APIRouter, Depends, Query

from ..database import activity_collection, serialize
from ..dependencies import require_admin
from ..models import ActivityOut

router = APIRouter(prefix="/activity", tags=["admin: activity"])


@router.get("", response_model=list[ActivityOut])
async def list_activity(
    admin: dict = Depends(require_admin),
    user_id: str = Query(default="", description="Filter by a specific user id"),
    action: str = Query(default="", description="Filter by action type"),
    limit: int = Query(default=200, ge=1, le=1000),
):
    """Return activity records, newest first, with optional filters."""
    query: dict = {}
    if user_id:
        query["user_id"] = user_id
    if action:
        query["action"] = action

    cursor = activity_collection.find(query).sort("timestamp", -1).limit(limit)
    return [serialize(doc) for doc in await cursor.to_list(length=limit)]
