"""多租户规则服务，先实现最小角色继承规则。"""


class MembershipRuleEngine:
    """封装 workspace/project 角色继承判断，避免权限逻辑散落在接口层。"""

    _workspace_roles = {"owner", "admin", "member", "viewer"}
    _project_roles = {"manager", "contributor", "reader"}

    def can_view_project(self, workspace_role: str, project_role: str) -> bool:
        """已有合法 workspace 成员身份时，reader 级别以上 project 角色即可查看项目。"""
        if workspace_role not in self._workspace_roles:
            return False
        return project_role in self._project_roles
