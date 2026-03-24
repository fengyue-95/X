"""任务域状态模型定义。"""

from __future__ import annotations

from uuid import uuid4

from sqlalchemy import JSON, String
from sqlalchemy.orm import DeclarativeBase, Mapped, mapped_column


class Base(DeclarativeBase):
    """任务域 ORM 模型基类，供测试和后续迁移共用 metadata。"""


class RunStepModel(Base):
    """表示 DAG 中单个执行节点的最小持久化结构。"""

    __tablename__ = "run_steps"

    step_id: Mapped[str] = mapped_column(
        String(64),
        primary_key=True,
        default=lambda: f"step-{uuid4().hex[:12]}",
    )
    run_id: Mapped[str] = mapped_column(String(64), index=True)
    step_type: Mapped[str] = mapped_column(String(32))
    dependency_ids: Mapped[list[str]] = mapped_column(JSON, default=list)
    status: Mapped[str] = mapped_column(String(32), default="pending")
