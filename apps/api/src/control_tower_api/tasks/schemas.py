"""任务域 schema 定义。"""

from pydantic import BaseModel


class TaskRecord(BaseModel):
    """统一表示任务主对象的最小状态。"""

    task_id: str
    workspace_id: str
    project_id: str
    title: str
    status: str


class RunRecord(BaseModel):
    """统一表示一次任务执行实例。"""

    run_id: str
    task_id: str
    status: str


class StepRecord(BaseModel):
    """统一表示服务层返回的根计划节点。"""

    step_id: str
    run_id: str
    step_type: str
    status: str


class TaskCreationResult(BaseModel):
    """封装任务创建时一次性返回的 task / run / root step。"""

    task: TaskRecord
    run: RunRecord
    root_step: StepRecord


class TaskCreateRequest(BaseModel):
    """定义创建任务接口的输入结构。"""

    workspace_id: str
    project_id: str
    title: str
