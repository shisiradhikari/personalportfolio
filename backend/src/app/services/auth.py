from datetime import UTC, datetime
from typing import Any

from fastapi.concurrency import run_in_threadpool

from app.core.config import Settings
from app.core.exceptions import Unauthorized
from app.core.security import (
    TokenType,
    create_token,
    decode_token,
    hash_password,
    verify_password,
)
from app.db.mongo import Database
from app.repositories.users import UserRepository

User = dict[str, Any]


class AuthService:
    def __init__(self, db: Database, settings: Settings):
        self.users = UserRepository(db)
        self.settings = settings

    async def login(self, email: str, password: str) -> User:
        user = await self.users.find_by_email(email)
        stored = user["password_hash"] if user and user["is_active"] else None
        # Argon2 is deliberately slow, so keep it off the event loop.
        if not await run_in_threadpool(verify_password, password, stored) or user is None:
            raise Unauthorized("Email or password is incorrect.")
        return user

    async def user_from_token(self, token: str | None, token_type: TokenType) -> User:
        payload = decode_token(self.settings, token, token_type) if token else None
        user = await self.users.get_active(payload["sub"]) if payload else None
        if payload is None or user is None or payload.get("ver") != user["token_version"]:
            raise Unauthorized("Please sign in.", {"WWW-Authenticate": "Bearer"})
        return user

    def token(self, user: User, token_type: TokenType) -> str:
        return create_token(self.settings, user, token_type)

    async def logout(self, user: User) -> None:
        await self.users.revoke_tokens(user["_id"])

    async def ensure_admin(self) -> None:
        email, password = self.settings.admin_email, self.settings.admin_password
        if not email or not password or await self.users.any():
            return
        await self.users.insert(
            {
                "email": email.lower(),
                "password_hash": hash_password(password.get_secret_value()),
                "display_name": "Admin",
                "role": "admin",
                "is_active": True,
                "token_version": 0,
                "created_at": datetime.now(UTC),
            }
        )
