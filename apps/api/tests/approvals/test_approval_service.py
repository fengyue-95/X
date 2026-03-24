"""验证审批服务和审批接口的最小行为。"""

from fastapi.testclient import TestClient

from control_tower_api.approvals.models import ApprovalRequest
from control_tower_api.approvals.service import ApprovalService, InMemoryApprovalRepository
from control_tower_api.main import create_app


def build_pending_approval() -> ApprovalRequest:
    """构造一个待审批对象，方便服务层和接口层复用。"""
    return ApprovalRequest(
        approval_id="approval-1",
        workspace_id="ws-1",
        project_id="proj-1",
        task_id="task-1",
        run_id="run-1",
        step_id="step-9",
        status="pending",
        risk_level="high",
        action_summary="写入目标仓库文件",
        requested_by="agent-executor",
        decided_by=None,
    )


def test_approval_service_marks_request_as_approved() -> None:
    """审批服务在通过动作后必须返回 approved 状态和审批人。"""
    fake_repo = InMemoryApprovalRepository(seed_requests=[build_pending_approval()])
    service = ApprovalService(fake_repo)

    approval = service.approve("approval-1", actor_id="user-1")

    assert approval.status == "approved"
    assert approval.decided_by == "user-1"


def test_approval_decision_endpoint_returns_updated_approval() -> None:
    """审批接口必须把统一决策请求转换成更新后的审批对象。"""
    approval_service = ApprovalService(
        InMemoryApprovalRepository(seed_requests=[build_pending_approval()])
    )
    app = create_app(approval_service=approval_service)

    with TestClient(app) as client:
        response = client.post(
            "/approvals/approval-1/decision",
            json={"decision": "approved", "actor_id": "user-1"},
        )

    assert response.status_code == 200
    assert response.json()["status"] == "approved"
    assert response.json()["decided_by"] == "user-1"
