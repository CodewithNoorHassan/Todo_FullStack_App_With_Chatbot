from pydantic_settings import BaseSettings, SettingsConfigDict
from typing import Optional
import os
from dotenv import load_dotenv

# Load environment variables from .env file
load_dotenv()


class Settings(BaseSettings):
    # Database settings
    neon_database_url: Optional[str] = None
    database_url: str = "sqlite:///./todoapp.db"

    # Authentication settings
    BETTER_AUTH_SECRET: str = ""
    BETTER_AUTH_URL: str = "http://localhost:3000"

    # Application settings
    APP_ENV: str = "development"
    LOG_LEVEL: str = "info"

    # JWT settings
    jwt_algorithm: str = "HS256"
    access_token_expire_minutes: int = 1440  # 24 hours for development

    model_config = SettingsConfigDict(
        env_file=".env",
        env_file_encoding="utf-8",
        extra="ignore"
    )

    @property
    def secret_key(self) -> str:
        return self.BETTER_AUTH_SECRET

    def __init__(self, **data):
        super().__init__(**data)
        # If NEON_DATABASE_URL is provided, use it as the primary database URL
        if self.neon_database_url:
            self.database_url = self.neon_database_url


settings = Settings()