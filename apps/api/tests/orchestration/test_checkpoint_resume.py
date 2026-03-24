"""验证 checkpoint 恢复规划逻辑。"""

from dataclasses import dataclass

from control_tower_api.orchestration.checkpoints import ResumePlanner


@dataclass
class FakeStep:
    """最小 step 对象，用来表达 checkpoint 提交状态。"""

    step_id: str
    status: str
    checkpoint_committed: bool


def test_resume_skips_committed_steps() -> None:
    """已经完成并提交 checkpoint 的 step 不能被重新调度。"""
    planner = ResumePlanner()
    steps = planner.steps_to_resume(
        [
            FakeStep("a", status="completed", checkpoint_committed=True),
            FakeStep("b", status="failed", checkpoint_committed=False),
        ],
    )
    assert [step.step_id for step in steps] == ["b"]
