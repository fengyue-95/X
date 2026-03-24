"""验证任务 WebSocket 流的最小消息契约。"""

from fastapi.testclient import TestClient

from control_tower_api.main import create_app
from control_tower_api.realtime.event_bus import InMemoryEventBus
from control_tower_api.realtime.event_types import TaskEvent


def test_websocket_streams_task_event() -> None:
    """当事件总线收到对应 task 事件时，WebSocket 必须立即向客户端推送统一结构。"""
    event_bus = InMemoryEventBus()
    app = create_app(event_bus=event_bus)

    with TestClient(app) as client:
        with client.websocket_connect("/ws/tasks?task_id=task-1") as socket:
            event_bus.publish(
                TaskEvent(
                    event_type="task_completed",
                    workspace_id="ws-1",
                    project_id="proj-1",
                    task_id="task-1",
                    run_id="run-1",
                    step_id="step-2",
                    payload={"result": "ok"},
                )
            )
            message = socket.receive_json()

    assert message["event_type"] == "task_completed"
    assert message["task_id"] == "task-1"
    assert message["workspace_id"] == "ws-1"
    assert message["payload"] == {"result": "ok"}
