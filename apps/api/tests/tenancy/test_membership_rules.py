"""验证 workspace/project 角色继承的最小规则。"""

from control_tower_api.tenancy.service import MembershipRuleEngine


def test_project_role_inherits_workspace_membership() -> None:
    """已有 workspace 成员身份时，reader 级 project 角色至少允许查看项目。"""
    rule = MembershipRuleEngine()
    result = rule.can_view_project(
        workspace_role="member",
        project_role="reader",
    )
    assert result is True
