"""审批域模型定义。"""

from dataclasses import dataclass


@dataclass(slots=True)
class ApprovalRequest:
    """表示一个待审批动作的最小结构。"""

    approval_id: str
    task_id: str
    status: str
