"""验证任务创建服务的最小初始化行为。"""

from control_tower_api.tasks.service import InMemoryTaskRepository, TaskService


def test_create_task_creates_run_and_root_step() -> None:
    """创建任务时必须同时创建 Run 和根计划节点。"""
    service = TaskService(task_repo=InMemoryTaskRepository())
    created = service.create_task(
        workspace_id="ws-1",
        project_id="proj-1",
        title="分析某网站并提交总结",
    )

    assert created.task.status == "created"
    assert created.run.status == "planning"
    assert created.root_step.step_type == "plan"
