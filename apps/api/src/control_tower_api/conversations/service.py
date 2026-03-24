"""会话消息与 task/run 桥接服务。"""

from __future__ import annotations

from dataclasses import asdict

from control_tower_api.conversations.models import ConversationMessageRecord, ConversationRecord
from control_tower_api.conversations.schemas import (
    ConversationMessageDispatchResult,
    ConversationMessageView,
)
from control_tower_api.tasks.service import InMemoryTaskRepository, TaskService


class InMemoryConversationRepository:
    """用内存结构承载会话上下文和消息历史。"""

    def __init__(self) -> None:
        self._conversations = {
            1: ConversationRecord(
                conversation_id=1,
                workspace_id="ws-1",
                project_id="proj-1",
                title="默认会话",
                created_by=1,
            )
        }
        self._messages: dict[int, list[ConversationMessageRecord]] = {1: []}

    def get_conversation(self, conversation_id: int) -> ConversationRecord:
        """读取会话上下文，不存在时抛出 KeyError。"""
        return self._conversations[conversation_id]

    def append_message(self, message: ConversationMessageRecord) -> ConversationMessageRecord:
        """向指定会话追加消息，并返回其本身以便链式使用。"""
        self._messages.setdefault(message.conversation_id, []).append(message)
        return message


def build_default_conversation_service(
    task_service: TaskService | None = None,
) -> "ConversationService":
    """构造默认会话服务，供 API 和测试复用。"""
    return ConversationService(
        conversation_repo=InMemoryConversationRepository(),
        task_service=task_service or TaskService(InMemoryTaskRepository()),
    )


class ConversationService:
    """负责把会话消息转换为 task/run 启动动作。"""

    def __init__(self, conversation_repo: InMemoryConversationRepository, task_service: TaskService) -> None:
        self._conversation_repo = conversation_repo
        self._task_service = task_service

    def send_user_message(
        self,
        *,
        conversation_id: int,
        text: str,
        created_by: int,
    ) -> ConversationMessageDispatchResult:
        """写入用户消息，并同步创建最小 task/run/root step。"""
        conversation = self._conversation_repo.get_conversation(conversation_id)
        task_bundle = self._task_service.create_task(
            workspace_id=str(conversation.workspace_id),
            project_id=str(conversation.project_id or "proj-1"),
            title=text[:80],
            user_goal=text,
        )
        message = self._conversation_repo.append_message(
            ConversationMessageRecord(
                conversation_id=conversation_id,
                role="user",
                message_type="text",
                content={"text": text},
                task_id=task_bundle.task.task_id,
                run_id=task_bundle.run.run_id,
                status="completed",
                created_by=created_by,
            )
        )
        return ConversationMessageDispatchResult(
            message=ConversationMessageView.model_validate(asdict(message)),
            task=task_bundle,
        )
