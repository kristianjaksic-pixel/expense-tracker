"""
Application configuration.
Author: Krisitan Jaksic (25253283) — individual submission

All settings are read from environment variables (or a local .env file) via
pydantic-settings. This keeps secrets such as the JWT signing key OUT of the
source code and version control. See backend/.env.example for the template.
"""

from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    # MongoDB connection. Defaults target a local MongoDB instance; override
    # with MONGO_URI in .env (e.g. a MongoDB Atlas connection string).
    mongo_uri: str = "mongodb://localhost:27017"
    db_name: str = "expense_tracker"

    # JWT settings. The default secret is a DEV-ONLY placeholder. You MUST set a
    # strong, random JWT_SECRET in .env before deploying. Generate one with:
    #   python -c "import secrets; print(secrets.token_hex(32))"
    jwt_secret: str = "dev-only-change-me-in-dot-env"
    jwt_algorithm: str = "HS256"
    access_token_expire_minutes: int = 60

    # Front-end origins allowed to call this API (CORS). Adjust if your Vite dev
    # server runs on a different port.
    cors_origins: list[str] = [
        "http://localhost:5173",
        "http://127.0.0.1:5173",
    ]

    # `extra="ignore"` lets the .env file contain variables this class does not
    # define (e.g. the SEED_ADMIN_* values, which are read directly by seed.py)
    # without raising a validation error.
    model_config = SettingsConfigDict(
        env_file=".env", env_file_encoding="utf-8", extra="ignore"
    )


# A single shared settings instance imported across the app.
settings = Settings()