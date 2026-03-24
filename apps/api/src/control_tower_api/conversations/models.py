"""chat-first 会话层模型定义。"""

from __future__ import annotations

from dataclasses import dataclass, field
from datetime import datetime
from typing import Any


@dataclass(slots=True)
class ConversationRecord:
    """表示一个聊天式任务会话的最小结构。"""

    workspace_id: str | int
    title: str
    created_by: int
    project_id: str | int | None = None
    conversation_id: int | None = None
    status: str = "active"
    last_message_at: datetime | None = None


@dataclass(slots=True)
class ConversationMessageRecord:
    """表示会话中的一条结构化消息。

    content 使用字典承载 JSON 语义，便于后续无缝映射到 PostgreSQL JSONB 字段。
    """

    conversation_id: int
    role: str
    message_type: str
    content: dict[str, Any] = field(default_factory=dict)
    task_id: str | None = None
    run_id: str | None = None
    status: str = "completed"
    created_by: int | None = None
