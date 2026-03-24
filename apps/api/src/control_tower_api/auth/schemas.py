"""认证域 schema 定义。"""

from pydantic import BaseModel


class TokenPair(BaseModel):
    """统一表示登录成功后返回的 access/refresh token 对。"""

    access_token: str
    refresh_token: str


class AuthUserProfile(BaseModel):
    """统一表示当前用户或注册成功用户的基本资料。"""

    user_id: str
    email: str
    display_name: str


class LoginRequest(BaseModel):
    """登录接口输入结构。"""

    email: str
    password: str


class LoginResponse(BaseModel):
    """登录接口输出结构，包含 token 与用户资料。"""

    access_token: str
    refresh_token: str
    user: AuthUserProfile


class RegisterRequest(BaseModel):
    """注册接口输入结构。"""

    email: str
    password: str
    display_name: str
    invite_code: str


class InviteCodeVerifyRequest(BaseModel):
    """邀请码校验接口输入结构。"""

    invite_code: str


class InviteCodeVerifyResponse(BaseModel):
    """邀请码校验接口输出结构。"""

    valid: bool
    status: str
    remaining_uses: int
