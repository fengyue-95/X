"""审批域模型定义。"""

from dataclasses import dataclass


@dataclass(slots=True)
class ApprovalRequest:
    """表示一个待审批动作的最小结构。

    这里同时保留 workspace/project/run/step 等主键字段，
    是为了让审批对象从一开始就具备多租户和任务回放需要的最小上下文。
    """

    approval_id: str
    workspace_id: str
    project_id: str
    task_id: str
    run_id: str
    step_id: str
    status: str
    risk_level: str
    action_summary: str
    requested_by: str
    decided_by: str | None
