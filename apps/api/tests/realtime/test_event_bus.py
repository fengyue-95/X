"""验证实时事件总线的最小发布与订阅行为。"""

from control_tower_api.realtime.event_bus import InMemoryEventBus
from control_tower_api.realtime.event_types import TaskEvent


def build_task_event(event_type: str = "task_status_changed") -> TaskEvent:
    """构造一条完整任务事件，避免每个测试重复拼接样板字段。"""
    return TaskEvent(
        event_type=event_type,
        workspace_id="ws-1",
        project_id="proj-1",
        task_id="task-1",
        run_id="run-1",
        step_id="step-1",
        payload={"source": "test"},
    )


def test_event_bus_delivers_event_to_task_subscribers() -> None:
    """同一个 task 的订阅者必须同步收到新发布的事件。"""
    received: list[TaskEvent] = []
    bus = InMemoryEventBus()
    bus.subscribe("task-1", received.append)

    bus.publish(build_task_event())

    assert [event.event_type for event in received] == ["task_status_changed"]
