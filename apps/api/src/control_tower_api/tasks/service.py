"""任务域服务实现。"""

from uuid import uuid4

from control_tower_api.tasks.schemas import (
    RunRecord,
    StepRecord,
    TaskCreationResult,
    TaskRecord,
)


class InMemoryTaskRepository:
    """用内存仓储支撑最小服务测试，避免在服务测试里耦合数据库实现。"""

    def create_task_bundle(
        self,
        workspace_id: str,
        project_id: str,
        title: str,
    ) -> TaskCreationResult:
        """创建 task/run/root-step 的最小组合对象。"""
        task_id = f"task-{uuid4().hex[:12]}"
        run_id = f"run-{uuid4().hex[:12]}"
        step_id = f"step-{uuid4().hex[:12]}"
        return TaskCreationResult(
            task=TaskRecord(
                task_id=task_id,
                workspace_id=workspace_id,
                project_id=project_id,
                title=title,
                status="created",
            ),
            run=RunRecord(
                run_id=run_id,
                task_id=task_id,
                status="planning",
            ),
            root_step=StepRecord(
                step_id=step_id,
                run_id=run_id,
                step_type="plan",
                status="pending",
            ),
        )


class TaskService:
    """负责任务创建时的主状态初始化，不掺杂调度和工具执行。"""

    def __init__(self, task_repo: InMemoryTaskRepository) -> None:
        self._task_repo = task_repo

    def create_task(
        self,
        workspace_id: str,
        project_id: str,
        title: str,
        user_goal: str | None = None,
    ) -> TaskCreationResult:
        """创建任务、运行实例和根计划节点。

        user_goal 当前先作为兼容参数保留，后续接入 PostgreSQL task 表时会落为正式字段。
        """
        return self._task_repo.create_task_bundle(
            workspace_id=workspace_id,
            project_id=project_id,
            title=user_goal or title,
        )
