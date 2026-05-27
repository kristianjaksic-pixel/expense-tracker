"""
Database seed script.
Author: Krisitan Jaksic (25253283) — individual submission

Populates the database with one admin account, one regular user, and a handful
of sample expenses and activity records so the app has data to show on first run.

Usage (from the backend/ directory, with your virtualenv active):
    python seed.py

Reads SEED_ADMIN_* values from the environment / .env if present.
"""

import asyncio
import os
from datetime import datetime, timedelta, timezone

from app.database import (
    activity_collection,
    expenses_collection,
    users_collection,
)
from app.security import hash_password

ADMIN_USERNAME = os.getenv("SEED_ADMIN_USERNAME", "admin")
ADMIN_EMAIL = os.getenv("SEED_ADMIN_EMAIL", "admin@example.com")
ADMIN_PASSWORD = os.getenv("SEED_ADMIN_PASSWORD", "admin123")

DEMO_USERNAME = "demo"
DEMO_EMAIL = "demo@example.com"
DEMO_PASSWORD = "demo123"

SAMPLE_EXPENSES = [
    {"amount": 42.50, "category": "Groceries", "description": "Weekly shop", "days_ago": 1},
    {"amount": 13.00, "category": "Transport", "description": "Bus top-up", "days_ago": 2},
    {"amount": 79.99, "category": "Utilities", "description": "Electricity bill", "days_ago": 5},
    {"amount": 24.80, "category": "Dining", "description": "Lunch with friends", "days_ago": 6},
    {"amount": 150.00, "category": "Health", "description": "Dentist appointment", "days_ago": 9},
]


async def main() -> None:
    # Start from a clean slate so re-running the seed is idempotent.
    await users_collection.delete_many({})
    await expenses_collection.delete_many({})
    await activity_collection.delete_many({})

    now = datetime.now(timezone.utc)

    # Admin account.
    admin_result = await users_collection.insert_one(
        {
            "username": ADMIN_USERNAME,
            "email": ADMIN_EMAIL,
            "password_hash": hash_password(ADMIN_PASSWORD),
            "role": "admin",
            "created_at": now,
        }
    )

    # Regular demo account.
    demo_result = await users_collection.insert_one(
        {
            "username": DEMO_USERNAME,
            "email": DEMO_EMAIL,
            "password_hash": hash_password(DEMO_PASSWORD),
            "role": "user",
            "created_at": now,
        }
    )
    demo_id = str(demo_result.inserted_id)

    # Sample expenses owned by the demo user.
    for item in SAMPLE_EXPENSES:
        expense_date = (now - timedelta(days=item["days_ago"])).date().isoformat()
        await expenses_collection.insert_one(
            {
                "user_id": demo_id,
                "amount": item["amount"],
                "category": item["category"],
                "description": item["description"],
                "date": expense_date,
                "created_at": now,
            }
        )

    # A couple of activity entries.
    await activity_collection.insert_many(
        [
            {
                "user_id": demo_id,
                "username": DEMO_USERNAME,
                "action": "login",
                "detail": "User logged in",
                "timestamp": now - timedelta(hours=2),
            },
            {
                "user_id": demo_id,
                "username": DEMO_USERNAME,
                "action": "create_expense",
                "detail": "Groceries: 42.5",
                "timestamp": now - timedelta(hours=1),
            },
        ]
    )

    print("Seed complete.")
    print(f"  Admin login -> username: {ADMIN_USERNAME}  password: {ADMIN_PASSWORD}")
    print(f"  Demo login  -> username: {DEMO_USERNAME}  password: {DEMO_PASSWORD}")


if __name__ == "__main__":
    asyncio.run(main())
