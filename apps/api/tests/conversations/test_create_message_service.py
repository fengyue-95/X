"""验证聊天消息与 task/run 桥接服务。"""

from control_tower_api.conversations.service import (
    ConversationService,
    InMemoryConversationRepository,
)
from control_tower_api.tasks.service import InMemoryTaskRepository, TaskService


def test_send_user_message_creates_task_bundle() -> None:
    """用户消息进入会话后必须同步创建 task/run/root step。"""
    service = ConversationService(
        conversation_repo=InMemoryConversationRepository(),
        task_service=TaskService(InMemoryTaskRepository()),
    )

    created = service.send_user_message(
        conversation_id=1,
        text="帮我调研官网并总结",
        created_by=1,
    )

    assert created.task.task.status == "created"
    assert created.message.role == "user"
