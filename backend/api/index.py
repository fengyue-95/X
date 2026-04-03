from __future__ import annotations

import os

from fastapi import FastAPI, HTTPException, Response
from fastapi.middleware.cors import CORSMiddleware

from api.cookie import router as cookie_router
from api.cookie import set_session_cookies
from core.auth_service import AuthService, AuthServiceError, LoginResult
from api.user import router as user_router
from db.invite_code_usages import InviteCodeUsagesRepository
from db.invite_codes import InviteCodesRepository
from db.postgres import get_connection
from db.users import UsersRepository
from model.api.index.request import (
    LoginRequest,
    RegisterRequest,
    VerifyInviteCodeRequest,
)
from model.api.index.response import (
    LoginResponse,
    LoginUserResponse,
    RegisterResponse,
    VerifyInviteCodeResponse,
)

app = FastAPI(title="Control Tower Auth API", version="0.1.0")


def _resolve_cors_origins() -> list[str]:
    configured = os.getenv("CORS_ALLOW_ORIGINS")
    if configured:
        origins = [item.strip() for item in configured.split(",") if item.strip()]
        if origins:
            return origins
    return ["http://localhost:5173", "http://127.0.0.1:5173"]


app.add_middleware(
    CORSMiddleware,
    allow_origins=_resolve_cors_origins(),
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)
app.include_router(user_router)
app.include_router(cookie_router)


def _build_service(connection: object) -> AuthService:
    users_repo = UsersRepository(connection)
    invite_codes_repo = InviteCodesRepository(connection)
    invite_code_usages_repo = InviteCodeUsagesRepository(connection)
    return AuthService(users_repo, invite_codes_repo, invite_code_usages_repo)


def _build_login_response(result: LoginResult) -> LoginResponse:
    return LoginResponse(
        access_token=result.access_token,
        refresh_token=result.refresh_token,
        user=LoginUserResponse(
            user_id=result.user.id,
            email=result.user.email,
            display_name=result.user.display_name,
        ),
    )


@app.get("/healthz")
def health_check() -> dict[str, str]:
    return {"status": "ok"}


@app.post("/api/auth/register", response_model=RegisterResponse)
def register(payload: RegisterRequest) -> RegisterResponse:
    with get_connection() as connection:
        service = _build_service(connection)
        try:
            user = service.register(
                display_name=payload.display_name,
                email=payload.email,
                password=payload.password,
                invite_code=payload.invite_code,
            )
            connection.commit()
            return RegisterResponse(
                user_id=user.id,
                email=user.email,
                display_name=user.display_name,
            )
        except AuthServiceError as exc:
            connection.rollback()
            raise HTTPException(status_code=exc.status_code, detail=exc.detail) from exc
        except Exception:
            connection.rollback()
            raise


@app.post("/api/auth/login", response_model=LoginResponse)
def login(payload: LoginRequest, response: Response) -> LoginResponse:
    with get_connection() as connection:
        service = _build_service(connection)
        try:
            login_result = service.login(email=payload.email, password=payload.password)
            connection.commit()
            set_session_cookies(response, login_result.user.id)
            return _build_login_response(login_result)
        except AuthServiceError as exc:
            connection.rollback()
            raise HTTPException(status_code=exc.status_code, detail=exc.detail) from exc
        except Exception:
            connection.rollback()
            raise


@app.post("/api/auth/invite-codes/verify", response_model=VerifyInviteCodeResponse)
def verify_invite_code(payload: VerifyInviteCodeRequest) -> VerifyInviteCodeResponse:
    with get_connection() as connection:
        service = _build_service(connection)
        verification = service.verify_invite_code(payload.invite_code)
        return VerifyInviteCodeResponse(
            valid=verification.valid,
            status=verification.status,
            remaining_uses=verification.remaining_uses,
        )
