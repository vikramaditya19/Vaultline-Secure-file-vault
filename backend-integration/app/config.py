"""Settings, read from environment variables or backend-integration/.env."""

from pathlib import Path
from typing import Literal

from pydantic import model_validator
from pydantic_settings import BaseSettings, SettingsConfigDict

BASE_DIR = Path(__file__).resolve().parents[1]
DEV_SECRET_KEY = "vaultline-development-key-change-before-production"


class Settings(BaseSettings):
    APP_NAME: str = "Vaultline Secure File Vault"
    API_VERSION: str = "1.1.0"
    ENVIRONMENT: Literal["development", "test", "production"] = "development"

    # SQLite needs no setup. For PostgreSQL use
    # postgresql+psycopg://user:password@host/database
    DATABASE_URL: str = f"sqlite:///{(BASE_DIR / 'vaultline.db').as_posix()}"
    DATABASE_ECHO: bool = False

    SECRET_KEY: str = DEV_SECRET_KEY
    ALGORITHM: str = "HS256"
    ACCESS_TOKEN_EXPIRE_MINUTES: int = 1440

    # Only ciphertext is ever written here.
    UPLOAD_DIR: Path = BASE_DIR / "uploads"
    MAX_FILE_SIZE: int = 100 * 1024 * 1024

    # Attempts allowed per window on register, salt lookup and login.
    RATE_LIMIT_ENABLED: bool = True
    RATE_LIMIT_WINDOW_SECONDS: int = 60
    AUTH_RATE_LIMIT: int = 10
    AUTH_RATE_LIMIT_PER_ADDRESS: int = 60

    CORS_ORIGINS: list[str] = [
        "http://localhost:5173",
        "http://localhost:3000",
        "http://127.0.0.1:5173",
    ]

    model_config = SettingsConfigDict(
        env_file=BASE_DIR / ".env",
        env_file_encoding="utf-8",
        extra="ignore",
        case_sensitive=False,
    )

    @model_validator(mode="after")
    def validate_production_secret(self):
        """Refuse to start in production with a weak signing key."""
        if self.ENVIRONMENT != "production":
            return self
        if self.SECRET_KEY == DEV_SECRET_KEY:
            raise ValueError("SECRET_KEY must be set to a unique value in production")
        if len(self.SECRET_KEY) < 32:
            raise ValueError("SECRET_KEY must contain at least 32 characters in production")
        return self


settings = Settings()
settings.UPLOAD_DIR.mkdir(parents=True, exist_ok=True)
