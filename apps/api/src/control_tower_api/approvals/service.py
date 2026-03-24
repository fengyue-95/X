"""审批服务实现。"""

from __future__ import annotations

from dataclasses import replace
from typing import Protocol

from control_tower_api.approvals.models import ApprovalRequest


class ApprovalRepository(Protocol):
    """定义审批仓储最小契约，避免服务层绑定具体存储实现。"""

    def get(self, approval_id: str) -> ApprovalRequest | None:
        """按主键读取审批对象；找不到时返回空值。"""

    def save(self, approval: ApprovalRequest) -> ApprovalRequest:
        """保存审批对象并返回最新状态。"""


class ApprovalNotFoundError(LookupError):
    """在仓储中找不到审批对象时抛出，供 API 层统一转换错误。"""


class InMemoryApprovalRepository:
    """用内存字典承载审批状态，保证服务测试不依赖数据库。"""

    def __init__(self, seed_requests: list[ApprovalRequest] | None = None) -> None:
        self._requests = {
            request.approval_id: request for request in (seed_requests or [])
        }

    def get(self, approval_id: str) -> ApprovalRequest | None:
        """返回指定审批对象，供服务层读取当前状态。"""
        return self._requests.get(approval_id)

    def save(self, approval: ApprovalRequest) -> ApprovalRequest:
        """保存审批对象的新状态，并返回它以方便链式调用。"""
        self._requests[approval.approval_id] = approval
        return approval


class ApprovalService:
    """统一封装审批通过、拒绝和后续审计落点。"""

    def __init__(self, repository: ApprovalRepository) -> None:
        self._repository = repository

    def approve(self, approval_id: str, actor_id: str) -> ApprovalRequest:
        """把待审批动作标记为已通过，并记录最终审批人。"""
        approval = self._load(approval_id)
        return self._repository.save(
            replace(approval, status="approved", decided_by=actor_id)
        )

    def reject(self, approval_id: str, actor_id: str) -> ApprovalRequest:
        """把待审批动作标记为已拒绝，并记录最终审批人。"""
        approval = self._load(approval_id)
        return self._repository.save(
            replace(approval, status="rejected", decided_by=actor_id)
        )

    def _load(self, approval_id: str) -> ApprovalRequest:
        """集中处理仓储查询和不存在错误，避免多个入口重复判断。"""
        approval = self._repository.get(approval_id)
        if approval is None:
            raise ApprovalNotFoundError(f"approval {approval_id} not found")
        return approval
