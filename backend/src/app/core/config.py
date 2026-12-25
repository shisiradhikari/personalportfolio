from functools import lru_cache
from pathlib import Path

from pydantic import EmailStr, Field, SecretStr
from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    model_config = SettingsConfigDict(env_file=".env", extra="ignore", env_ignore_empty=True)

    mongodb_uri: str = "mongodb://localhost:27017"
    mongodb_database: str = "portfolio"

    jwt_secret: SecretStr = Field(min_length=32)
    access_token_expire_minutes: int = 30
    refresh_token_expire_days: int = 7
    # Must be true in production, where the site is served over HTTPS.
    cookie_secure: bool = False

    # Used once, to create the admin when the database has no user yet.
    admin_email: EmailStr | None = None
    admin_password: SecretStr | None = Field(default=None, min_length=10)

    github_username: str | None = None
    github_token: SecretStr | None = None

    media_dir: Path = Path("media")
    seed_content: bool = True
    debug: bool = False


@lru_cache
def get_settings() -> Settings:
    return Settings()  # type: ignore[call-arg]
