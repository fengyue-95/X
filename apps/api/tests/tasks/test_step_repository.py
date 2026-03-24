"""验证 RunStep 依赖边和状态字段可以稳定持久化。"""

from sqlalchemy import create_engine
from sqlalchemy.orm import Session

from control_tower_api.tasks.models import Base
from control_tower_api.tasks.repository import RunStepRepository


def test_repository_persists_step_dependencies() -> None:
    """Repository 必须完整保留 dependency_ids 和初始状态。"""
    engine = create_engine("sqlite+pysqlite:///:memory:", future=True)
    Base.metadata.create_all(engine)

    with Session(engine) as session:
        repo = RunStepRepository(session)
        saved = repo.create_step(
            run_id="run-1",
            step_type="research",
            dependency_ids=["step-a", "step-b"],
        )

        assert saved.dependency_ids == ["step-a", "step-b"]
        assert saved.status == "pending"
