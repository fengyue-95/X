"""后端应用入口，只负责组装应用对象和基础路由。"""

from fastapi import FastAPI

from control_tower_api.approvals.router import router as approvals_router
from control_tower_api.approvals.service import ApprovalService, InMemoryApprovalRepository
from control_tower_api.auth.router import router as auth_router
from control_tower_api.auth.service import AuthService, build_default_auth_service
from control_tower_api.conversations.router import router as conversations_router
from control_tower_api.conversations.service import (
    ConversationService,
    build_default_conversation_service,
)
from control_tower_api.realtime.event_bus import InMemoryEventBus
from control_tower_api.realtime.websocket_router import router as websocket_router
from control_tower_api.tasks.router import router as tasks_router
from control_tower_api.tasks.service import InMemoryTaskRepository, TaskService


def create_app(
    *,
    event_bus: InMemoryEventBus | None = None,
    approval_service: ApprovalService | None = None,
    auth_service: AuthService | None = None,
    conversation_service: ConversationService | None = None,
    task_service: TaskService | None = None,
) -> FastAPI:
    """创建最小 FastAPI 应用，为后续挂载模块化路由提供统一入口。

    这里允许测试注入事件总线和审批服务，目的是把依赖装配与领域行为拆开，
    让 WebSocket、审批接口和后续 orchestrator 都能复用同一套应用工厂。
    """
    app = FastAPI(title="Control Tower API")
    app.state.event_bus = event_bus or InMemoryEventBus()
    app.state.approval_service = approval_service or ApprovalService(
        InMemoryApprovalRepository()
    )
    app.state.auth_service = auth_service or build_default_auth_service()
    app.state.task_service = task_service or TaskService(InMemoryTaskRepository())
    app.state.conversation_service = conversation_service or build_default_conversation_service(
        task_service=app.state.task_service
    )

    @app.get("/health")
    async def health() -> dict[str, str]:
        """返回稳定的健康检查结果，供 smoke test 和部署探活复用。"""
        return {"status": "ok"}

    app.include_router(auth_router)
    app.include_router(approvals_router)
    app.include_router(conversations_router)
    app.include_router(tasks_router)
    app.include_router(websocket_router)
    return app
