"""认证域模型定义。"""

from dataclasses import dataclass


@dataclass(slots=True)
class User:
    """最小用户模型，先满足本地账号登录服务的基本语义。"""

    user_id: str
    email: str
    password: str
