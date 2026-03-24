"""验证邀请码模型暴露注册所需的最小字段。"""

from control_tower_api.auth.models import InviteCodeRecord


def test_invite_code_exposes_usage_counters() -> None:
    """邀请码模型必须暴露最大次数和已使用次数，供注册逻辑判断。"""
    invite = InviteCodeRecord(code="INVITE-1", max_uses=3, used_count=1)

    assert invite.max_uses == 3
    assert invite.used_count == 1
