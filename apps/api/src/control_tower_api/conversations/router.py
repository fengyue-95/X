"""会话与消息接口定义。"""

from fastapi import APIRouter, Request, status

from control_tower_api.conversations.schemas import (
    ConversationMessageCreateRequest,
    ConversationMessageDispatchResult,
)
from control_tower_api.conversations.service import ConversationService
from control_tower_api.realtime.event_types import TaskEvent

router = APIRouter(prefix="/api/conversations", tags=["conversations"])


def get_conversation_service(request: Request) -> ConversationService:
    """从应用状态中获取会话服务。"""
    return request.app.state.conversation_service


@router.post(
    "/{conversation_id}/messages",
    response_model=ConversationMessageDispatchResult,
    status_code=status.HTTP_201_CREATED,
)
def create_conversation_message(
    conversation_id: int,
    payload: ConversationMessageCreateRequest,
    request: Request,
) -> ConversationMessageDispatchResult:
    """发送用户消息，并触发最小 task/run 创建流程。"""
    service = get_conversation_service(request)
    created = service.send_user_message(
        conversation_id=conversation_id,
        text=payload.text,
        created_by=1,
    )
    request.app.state.event_bus.publish(
        TaskEvent(
            event_type="conversation_message_created",
            workspace_id=created.task.task.workspace_id,
            project_id=created.task.task.project_id,
            task_id=created.task.task.task_id,
            run_id=created.task.run.run_id,
            step_id=created.task.root_step.step_id,
            payload={"text": payload.text, "conversation_id": conversation_id},
        )
    )
    return created
