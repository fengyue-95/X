"""验证 ready step 计算逻辑。"""

from dataclasses import dataclass

from control_tower_api.orchestration.scheduler import ReadyStepScheduler


@dataclass
class FakeStep:
    """最小 step 对象，确保测试聚焦在调度规则本身。"""

    step_id: str
    status: str
    dependency_ids: list[str]


def test_scheduler_returns_all_ready_steps() -> None:
    """依赖已满足的多个 step 必须能一次性全部进入 ready 集合。"""
    scheduler = ReadyStepScheduler()
    ready = scheduler.collect_ready_steps(
        steps=[
            FakeStep("a", "completed", []),
            FakeStep("b", "pending", ["a"]),
            FakeStep("c", "pending", ["a"]),
        ],
    )
    assert [step.step_id for step in ready] == ["b", "c"]
