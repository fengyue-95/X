"""任务接口定义。"""

from fastapi import APIRouter, Request, status

from control_tower_api.realtime.event_types import TaskEvent
from control_tower_api.tasks.schemas import TaskCreateRequest, TaskCreationResult
from control_tower_api.tasks.service import TaskService

router = APIRouter(prefix="/api/tasks", tags=["tasks"])


def get_task_service(request: Request) -> TaskService:
    """从应用状态中取得任务服务，避免路由自己组装依赖。"""
    return request.app.state.task_service


@router.post("", response_model=TaskCreationResult, status_code=status.HTTP_201_CREATED)
def create_task(
    payload: TaskCreateRequest,
    request: Request,
) -> TaskCreationResult:
    """创建最小任务闭环，并同步发布一条 task_created 事件。"""
    service = get_task_service(request)
    created = service.create_task(
        workspace_id=payload.workspace_id,
        project_id=payload.project_id,
        title=payload.title,
    )
    request.app.state.event_bus.publish(
        TaskEvent(
            event_type="task_created",
            workspace_id=created.task.workspace_id,
            project_id=created.task.project_id,
            task_id=created.task.task_id,
            run_id=created.run.run_id,
            step_id=created.root_step.step_id,
            payload={"title": created.task.title},
        )
    )
    return created
