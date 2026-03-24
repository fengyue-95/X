"""多租户域模型定义。"""

from dataclasses import dataclass


@dataclass(slots=True)
class Membership:
    """表示用户在 workspace 或 project 级别的成员关系。"""

    workspace_role: str
    project_role: str | None = None
