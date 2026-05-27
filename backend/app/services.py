"""
Small service layer for cross-cutting actions.
Author: Krisitan Jaksic (25253283) — individual submission

`log_activity` records an audit entry into the user_activity collection. It is
called from auth and expense endpoints so admins can later review who did what
(logins, logouts, and CRUD operations) from the admin dashboard.
"""

from datetime import datetime, timezone

from .database import activity_collection


async def log_activity(user_id: str, username: str, action: str, detail: str = "") -> None:
    """Insert a single audit record. Failures here must never break the main
    request, so callers treat logging as best-effort."""
    await activity_collection.insert_one(
        {
            "user_id": user_id,
            "username": username,
            "action": action,          # e.g. "login", "logout", "create_expense"
            "detail": detail,          # human-readable context
            "timestamp": datetime.now(timezone.utc),
        }
    )
