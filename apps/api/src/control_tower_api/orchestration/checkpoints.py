"""Checkpoint 恢复规划逻辑。"""


class ResumePlanner:
    """负责在恢复时筛选出真正需要重新调度的 step。"""

    def steps_to_resume(self, steps: list) -> list:
        """跳过已经提交 checkpoint 的 step，只返回未提交成功的节点。"""
        return [
            step
            for step in steps
            if not (step.status == "completed" and step.checkpoint_committed)
        ]
