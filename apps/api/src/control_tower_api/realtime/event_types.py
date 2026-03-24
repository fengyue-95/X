"""实时事件协议定义。"""

from datetime import datetime, timezone
from typing import Any

from pydantic import BaseModel, Field


class TaskEvent(BaseModel):
    """统一描述任务运行过程中可被前端消费的事件结构。

    所有实时事件都先收敛到这一个模型，后续无论来自模型流、工具日志、
    搜索结果还是浏览器会话，都能走同一条事件总线和 WebSocket 通道。
    """

    event_type: str
    workspace_id: str
    project_id: str
    task_id: str
    run_id: str
    step_id: str | None = None
    timestamp: datetime = Field(
        default_factory=lambda: datetime.now(tz=timezone.utc)
    )
    payload: dict[str, Any] = Field(default_factory=dict)
