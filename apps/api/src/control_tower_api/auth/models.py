"""认证域模型定义。"""

from dataclasses import dataclass
from datetime import datetime


@dataclass(slots=True)
class User:
    """最小用户模型，先满足本地账号登录服务的基本语义。"""

    user_id: str
    email: str
    password: str
    display_name: str | None = None


@dataclass(slots=True)
class InviteCodeRecord:
    """表示邀请码最小状态，供注册与邀请码校验流程复用。"""

    code: str
    max_uses: int
    used_count: int
    status: str = "active"
    expires_at: datetime | None = None


@dataclass(slots=True)
class InviteCodeUsageRecord:
    """记录邀请码被哪个用户使用，便于后续审计。"""

    invite_code_id: int
    user_id: int
    used_at: datetime


@dataclass(slots=True)
class UserSessionRecord:
    """表示刷新令牌会话的最小结构。"""

    user_id: int
    refresh_token_hash: str
    expires_at: datetime
