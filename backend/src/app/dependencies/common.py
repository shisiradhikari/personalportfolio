from typing import Annotated, Any

from fastapi import Depends, Query, Request
from fastapi.security import HTTPAuthorizationCredentials, HTTPBearer

from app.core.config import Settings
from app.db.mongo import Database
from app.services.articles import ArticleService
from app.services.auth import AuthService


def get_db(request: Request) -> Database:
    return request.app.state.db


def get_app_settings(request: Request) -> Settings:
    return request.app.state.settings


Db = Annotated[Database, Depends(get_db)]
AppSettings = Annotated[Settings, Depends(get_app_settings)]


def get_articles(db: Db) -> ArticleService:
    return ArticleService(db)


def get_auth(db: Db, settings: AppSettings) -> AuthService:
    return AuthService(db, settings)


Articles = Annotated[ArticleService, Depends(get_articles)]
Auth = Annotated[AuthService, Depends(get_auth)]

_bearer = HTTPBearer(auto_error=False)


async def require_admin(
    auth: Auth, credentials: Annotated[HTTPAuthorizationCredentials | None, Depends(_bearer)]
) -> dict[str, Any]:
    return await auth.user_from_token(credentials.credentials if credentials else None, "access")


Admin = Annotated[dict[str, Any], Depends(require_admin)]
PageNumber = Annotated[int, Query(ge=1, le=10_000)]
PageSize = Annotated[int, Query(ge=1, le=100)]
SearchText = Annotated[str | None, Query(max_length=100)]
