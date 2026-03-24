"""验证本地账号登录服务的最小契约。"""

from dataclasses import dataclass

from control_tower_api.auth.service import AuthService


@dataclass
class FakeUser:
    """最小用户对象，确保测试聚焦在认证服务行为本身。"""

    user_id: str
    email: str
    password: str


class FakeUserRepo:
    """用内存仓库替代数据库，先锁定服务契约。"""

    def get_by_email(self, email: str) -> FakeUser | None:
        if email == "owner@example.com":
            return FakeUser(user_id="user-1", email=email, password="secret")
        return None


class FakeTokenSigner:
    """用固定 token 输出代替真实签名器，避免测试依赖加密细节。"""

    def issue_for_user(self, user: FakeUser) -> object:
        return type(
            "TokenPair",
            (),
            {
                "access_token": "access-token",
                "refresh_token": "refresh-token",
            },
        )()


def test_login_service_returns_tokens_for_valid_user() -> None:
    """登录成功时必须返回 access/refresh token 对。"""
    service = AuthService(user_repo=FakeUserRepo(), token_signer=FakeTokenSigner())
    result = service.login(email="owner@example.com", password="secret")
    assert result.access_token == "access-token"
    assert result.refresh_token == "refresh-token"
