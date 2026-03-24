"""多租户域 schema 定义。"""

from pydantic import BaseModel


class AccessDecision(BaseModel):
    """统一表达权限判断结果，避免页面和接口层各自发明返回结构。"""

    allowed: bool
