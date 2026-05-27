"""
FastAPI application entry point.
Author: Krisitan Jaksic (25253283) — individual submission

Run locally with:
    uvicorn app.main:app --reload
Interactive API docs are then available at http://localhost:8000/docs
"""

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from .config import settings
from .routers import activity, auth, expenses, users

app = FastAPI(
    title="Expense Tracker API",
    description="A simple personal expense tracker with JWT auth and an admin panel.",
    version="1.0.0",
)

# Allow the React dev server to call this API from the browser.
app.add_middleware(
    CORSMiddleware,
    allow_origins=settings.cors_origins,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Register feature routers.
app.include_router(auth.router)
app.include_router(expenses.router)
app.include_router(users.router)
app.include_router(activity.router)


@app.get("/", tags=["health"])
async def health_check():
    """Simple endpoint to confirm the API is running."""
    return {"status": "ok", "service": "expense-tracker-api"}
