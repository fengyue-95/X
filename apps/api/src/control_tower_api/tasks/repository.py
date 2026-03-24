"""任务域仓储实现。"""

from sqlalchemy.orm import Session

from control_tower_api.tasks.models import RunStepModel


class RunStepRepository:
    """负责 RunStep 的最小持久化操作，避免服务层直接操作 ORM。"""

    def __init__(self, session: Session) -> None:
        self._session = session

    def create_step(
        self,
        run_id: str,
        step_type: str,
        dependency_ids: list[str],
    ) -> RunStepModel:
        """创建并返回一个新的 RunStep 持久化对象。"""
        step = RunStepModel(
            run_id=run_id,
            step_type=step_type,
            dependency_ids=dependency_ids,
            status="pending",
        )
        self._session.add(step)
        self._session.commit()
        self._session.refresh(step)
        return step
