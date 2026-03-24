"""验证最小任务创建接口闭环。"""

from fastapi.testclient import TestClient

from control_tower_api.main import create_app


def test_task_lifecycle_returns_initial_run_payload() -> None:
    """创建任务后必须立即返回 task、run 和根计划节点的初始状态。"""
    client = TestClient(create_app())

    response = client.post(
        "/api/tasks",
        json={
            "workspace_id": "ws-1",
            "project_id": "proj-1",
            "title": "抓取官网并总结",
        },
    )

    body = response.json()

    assert response.status_code == 201
    assert body["task"]["status"] == "created"
    assert body["run"]["status"] == "planning"
    assert body["root_step"]["step_type"] == "plan"
