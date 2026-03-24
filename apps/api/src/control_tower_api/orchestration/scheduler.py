"""Ready step 计算逻辑。"""


class ReadyStepScheduler:
    """负责从一组 step 中筛选出当前可以并行执行的节点。"""

    def collect_ready_steps(self, steps: list) -> list:
        """返回所有依赖已满足且尚未执行完成的 step。"""
        completed = {step.step_id for step in steps if step.status == "completed"}
        return [
            step
            for step in steps
            if step.status in {"pending", "ready"} and set(step.dependency_ids) <= completed
        ]
