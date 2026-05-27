"""
Database layer.
Author: Krisitan Jaksic (25253283) — individual submission

We use Motor (the async MongoDB driver) so database calls integrate cleanly with
FastAPI's async endpoints. The client connects lazily on first use, so importing
this module does not require a running MongoDB instance.
"""

from motor.motor_asyncio import AsyncIOMotorClient

from .config import settings

# One client for the whole application. Motor manages its own connection pool.
client = AsyncIOMotorClient(settings.mongo_uri)
db = client[settings.db_name]

# Our three conceptual entities, each backed by a MongoDB collection.
users_collection = db["users"]
expenses_collection = db["expenses"]
activity_collection = db["user_activity"]


def serialize(document: dict | None) -> dict | None:
    """Convert a raw MongoDB document into a JSON-friendly dict.

    MongoDB stores the primary key as an ObjectId under `_id`, which is not JSON
    serialisable. We expose it as a string `id` field instead and drop `_id`.
    """
    if document is None:
        return None
    document = dict(document)
    document["id"] = str(document.pop("_id"))
    return document
