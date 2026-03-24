"""认证服务只负责用户校验与 token 颁发，不掺杂 tenancy 规则。"""

from control_tower_api.auth.schemas import TokenPair


class AuthService:
    """封装本地账号登录流程，便于后续替换仓库或签名器实现。"""

    def __init__(self, user_repo, token_signer) -> None:
        self._user_repo = user_repo
        self._token_signer = token_signer

    def login(self, email: str, password: str) -> TokenPair:
        """校验邮箱密码，并返回标准 token 对。"""
        user = self._user_repo.get_by_email(email)
        if user is None or user.password != password:
            raise ValueError("invalid credentials")

        issued = self._token_signer.issue_for_user(user)
        return TokenPair(
            access_token=issued.access_token,
            refresh_token=issued.refresh_token,
        )
