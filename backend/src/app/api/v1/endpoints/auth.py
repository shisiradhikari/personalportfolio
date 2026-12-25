from typing import Annotated, Any

from fastapi import APIRouter, Cookie, Depends, Response

from app.core.rate_limit import login_limit
from app.dependencies.common import Admin, AppSettings, Auth
from app.schemas.misc import LoginIn, SessionOut, UserOut

router = APIRouter(prefix="/auth", tags=["auth"])

COOKIE = "refresh_token"
COOKIE_PATH = "/api/v1/auth"


def _start_session(
    response: Response, auth: Auth, settings: AppSettings, user: dict[str, Any]
) -> SessionOut:
    response.set_cookie(
        COOKIE,
        auth.token(user, "refresh"),
        max_age=settings.refresh_token_expire_days * 86400,
        path=COOKIE_PATH,
        httponly=True,
        secure=settings.cookie_secure,
        samesite="strict",
    )
    return SessionOut(access_token=auth.token(user, "access"), user=UserOut(**user))


@router.post("/login", dependencies=[Depends(login_limit)])
async def login(data: LoginIn, response: Response, auth: Auth, settings: AppSettings) -> SessionOut:
    user = await auth.login(data.email, data.password)
    return _start_session(response, auth, settings, user)


@router.post("/refresh")
async def refresh(
    response: Response,
    auth: Auth,
    settings: AppSettings,
    refresh_token: Annotated[str | None, Cookie()] = None,
) -> SessionOut:
    user = await auth.user_from_token(refresh_token, "refresh")
    return _start_session(response, auth, settings, user)


@router.post("/logout", status_code=204)
async def logout(user: Admin, response: Response, auth: Auth) -> None:
    await auth.logout(user)
    response.delete_cookie(COOKIE, path=COOKIE_PATH)
