from __future__ import annotations

import base64
import hashlib
import hmac
import json
import os
import time

from fastapi import APIRouter, Request, Response
from fastapi.responses import JSONResponse

from db.postgres import get_connection
from db.users import UsersRepository
from model.api.index.response import LoginUserResponse

router = APIRouter()

SESSION_COOKIE_NAME = "control_tower_session"
SESSION_MARKER_COOKIE_NAME = "control_tower_session_present"
SESSION_TTL_SECONDS = int(os.getenv("AUTH_SESSION_TTL_SECONDS", "604800"))


def _resolve_session_secret() -> bytes:
    return os.getenv("AUTH_SESSION_SECRET", "control-tower-dev-session-secret").encode("utf-8")


def _should_use_secure_cookies() -> bool:
    return os.getenv("AUTH_COOKIE_SECURE", "").strip().lower() in {"1", "true", "yes", "on"}


def _sign_session_payload(payload: str) -> str:
    return hmac.new(_resolve_session_secret(), payload.encode("utf-8"), hashlib.sha256).hexdigest()


def _build_session_cookie_value(user_id: int) -> str:
    payload = base64.urlsafe_b64encode(
        json.dumps(
            {
                "user_id": user_id,
                "expires_at": int(time.time()) + SESSION_TTL_SECONDS,
            },
            separators=(",", ":"),
        ).encode("utf-8")
    ).decode("ascii")
    return f"{payload}.{_sign_session_payload(payload)}"


def _read_session_user_id(cookie_value: str | None) -> int | None:
    if not cookie_value or "." not in cookie_value:
        return None

    payload_part, signature_part = cookie_value.rsplit(".", 1)
    expected_signature = _sign_session_payload(payload_part)

    if not hmac.compare_digest(signature_part, expected_signature):
        return None

    try:
        payload = json.loads(base64.urlsafe_b64decode(payload_part.encode("ascii")).decode("utf-8"))
    except (ValueError, TypeError, json.JSONDecodeError):
        return None

    expires_at = payload.get("expires_at")
    user_id = payload.get("user_id")

    if not isinstance(expires_at, int) or expires_at <= int(time.time()):
        return None
    if not isinstance(user_id, int) or user_id <= 0:
        return None

    return user_id


def set_session_cookies(response: Response, user_id: int) -> None:
    cookie_common = {
        "path": "/",
        "max_age": SESSION_TTL_SECONDS,
        "samesite": "lax",
        "secure": _should_use_secure_cookies(),
    }
    response.set_cookie(
        SESSION_COOKIE_NAME,
        _build_session_cookie_value(user_id),
        httponly=True,
        **cookie_common,
    )
    response.set_cookie(
        SESSION_MARKER_COOKIE_NAME,
        "1",
        httponly=False,
        **cookie_common,
    )


def clear_session_cookies(response: Response) -> None:
    response.delete_cookie(SESSION_COOKIE_NAME, path="/", samesite="lax")
    response.delete_cookie(SESSION_MARKER_COOKIE_NAME, path="/", samesite="lax")


def _build_session_expired_response(detail: str = "会话已失效。") -> JSONResponse:
    response = JSONResponse(status_code=401, content={"detail": detail})
    clear_session_cookies(response)
    return response


@router.get("/api/auth/session", response_model=LoginUserResponse)
def session(request: Request):
    user_id = _read_session_user_id(request.cookies.get(SESSION_COOKIE_NAME))
    if user_id is None:
        return _build_session_expired_response("未登录。")

    with get_connection() as connection:
        users_repo = UsersRepository(connection)
        user = users_repo.get_by_id(user_id)

    if user is None or user.status != "active":
        return _build_session_expired_response()

    return LoginUserResponse(
        user_id=user.id,
        email=user.email,
        display_name=user.display_name,
    )


@router.post("/api/auth/logout")
def logout(response: Response) -> dict[str, str]:
    clear_session_cookies(response)
    return {"status": "ok"}
