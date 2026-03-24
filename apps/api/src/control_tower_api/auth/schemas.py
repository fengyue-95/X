"""认证域 schema 定义。"""

from pydantic import BaseModel


class TokenPair(BaseModel):
    """统一表示登录成功后返回的 access/refresh token 对。"""

    access_token: str
    refresh_token: str
