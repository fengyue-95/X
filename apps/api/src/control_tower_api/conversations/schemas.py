"""会话与消息接口 schema。"""

from pydantic import BaseModel

from control_tower_api.tasks.schemas import TaskCreationResult


class ConversationMessageCreateRequest(BaseModel):
    """发送用户消息接口的输入结构。"""

    text: str


class ConversationMessageView(BaseModel):
    """会话消息对外返回结构。"""

    conversation_id: int
    role: str
    message_type: str
    content: dict
    task_id: str | None = None
    run_id: str | None = None
    status: str
    created_by: int | None = None


class ConversationMessageDispatchResult(BaseModel):
    """发送用户消息后的统一返回结构。"""

    message: ConversationMessageView
    task: TaskCreationResult
