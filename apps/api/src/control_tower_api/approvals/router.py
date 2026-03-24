"""审批接口定义。

审批路由只负责把 HTTP 请求映射到审批服务，不直接编排任务调度逻辑。
"""

from dataclasses import asdict

from fastapi import APIRouter, HTTPException, Request
from pydantic import BaseModel

from control_tower_api.approvals.models import ApprovalRequest
from control_tower_api.approvals.service import ApprovalNotFoundError, ApprovalService

router = APIRouter(prefix="/approvals", tags=["approvals"])


class ApprovalDecisionPayload(BaseModel):
    """统一描述审批中心提交的决策动作。"""

    decision: str
    actor_id: str


class ApprovalResponse(BaseModel):
    """定义审批接口返回结构，保证前后端契约稳定。"""

    approval_id: str
    workspace_id: str
    project_id: str
    task_id: str
    run_id: str
    step_id: str
    status: str
    risk_level: str
    action_summary: str
    requested_by: str
    decided_by: str | None


def get_approval_service(request: Request) -> ApprovalService:
    """从应用状态中取出审批服务，保持 router 不关心装配细节。"""
    return request.app.state.approval_service


def to_response(approval: ApprovalRequest) -> ApprovalResponse:
    """集中做模型转换，避免每个接口手写字段映射。"""
    return ApprovalResponse.model_validate(asdict(approval))


@router.post("/{approval_id}/decision", response_model=ApprovalResponse)
def decide_approval(
    approval_id: str,
    payload: ApprovalDecisionPayload,
    request: Request,
) -> ApprovalResponse:
    """根据客户端传入的决策动作更新审批状态。"""
    service = get_approval_service(request)
    try:
        if payload.decision == "approved":
            approval = service.approve(approval_id=approval_id, actor_id=payload.actor_id)
        elif payload.decision == "rejected":
            approval = service.reject(approval_id=approval_id, actor_id=payload.actor_id)
        else:
            raise HTTPException(status_code=422, detail="unsupported decision")
    except ApprovalNotFoundError as exc:
        raise HTTPException(status_code=404, detail=str(exc)) from exc
    return to_response(approval)
