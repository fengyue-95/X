"""认证路由定义。"""

from fastapi import APIRouter, HTTPException, Request, status

from control_tower_api.auth.schemas import (
    InviteCodeVerifyRequest,
    InviteCodeVerifyResponse,
    LoginRequest,
    LoginResponse,
    RegisterRequest,
)
from control_tower_api.auth.service import AuthService

router = APIRouter(prefix="/api/auth", tags=["auth"])


def get_auth_service(request: Request) -> AuthService:
    """从应用状态中获取认证服务，避免路由自己拼装依赖。"""
    return request.app.state.auth_service


@router.post("/register")
def register(payload: RegisterRequest, request: Request):
    """执行邀请码注册流程。"""
    service = get_auth_service(request)
    try:
        return service.register(
            email=payload.email,
            password=payload.password,
            display_name=payload.display_name,
            invite_code=payload.invite_code,
        )
    except ValueError as exc:
        raise HTTPException(status_code=400, detail=str(exc)) from exc


@router.post("/login", response_model=LoginResponse)
def login(payload: LoginRequest, request: Request) -> LoginResponse:
    """执行邮箱密码登录，并返回 token 与用户资料。"""
    service = get_auth_service(request)
    try:
        issued = service.login(email=payload.email, password=payload.password)
    except ValueError as exc:
        raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail=str(exc)) from exc

    return LoginResponse(
        access_token=issued.access_token,
        refresh_token=issued.refresh_token,
        user=service.get_current_user(),
    )


@router.post("/invite-codes/verify", response_model=InviteCodeVerifyResponse)
def verify_invite_code(
    payload: InviteCodeVerifyRequest,
    request: Request,
) -> InviteCodeVerifyResponse:
    """供注册页即时校验邀请码可用性。"""
    service = get_auth_service(request)
    return service.verify_invite_code(payload.invite_code)


@router.get("/me")
def me(request: Request):
    """返回当前用户资料，占位当前登录态查询。"""
    service = get_auth_service(request)
    return service.get_current_user()
