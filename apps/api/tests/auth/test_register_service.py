"""验证邀请码注册服务的最小行为。"""

from dataclasses import dataclass
from datetime import datetime, timedelta, timezone

from control_tower_api.auth.models import InviteCodeRecord
from control_tower_api.auth.service import AuthService


@dataclass
class FakeUser:
    """最小用户对象，供注册流程测试返回。"""

    user_id: str
    email: str
    password: str
    display_name: str


class FakeRegisterUserRepo:
    """用内存仓储替代数据库，聚焦注册流程本身。"""

    def __init__(self) -> None:
        self.created_user: FakeUser | None = None

    def get_by_email(self, email: str) -> FakeUser | None:
        return None

    def create_user(self, email: str, password: str, display_name: str) -> FakeUser:
        self.created_user = FakeUser(
            user_id="user-2",
            email=email,
            password=password,
            display_name=display_name,
        )
        return self.created_user


class FakeInviteRepo:
    """提供受控邀请码状态，避免测试依赖真实存储。"""

    def __init__(self) -> None:
        self.used_code: str | None = None

    def get_by_code(self, code: str) -> InviteCodeRecord | None:
        if code == "INVITE-1":
            return InviteCodeRecord(
                code="INVITE-1",
                max_uses=3,
                used_count=1,
                expires_at=datetime.now(tz=timezone.utc) + timedelta(days=1),
            )
        return None

    def mark_used(self, code: str, user_id: str) -> None:
        self.used_code = code


class FakeTokenSigner:
    """注册流程不依赖真实 token，但 AuthService 初始化仍要接收 signer。"""

    def issue_for_user(self, user: FakeUser) -> object:
        return type(
            "TokenPair",
            (),
            {
                "access_token": f"access-{user.user_id}",
                "refresh_token": f"refresh-{user.user_id}",
            },
        )()


def test_register_requires_valid_invite_code() -> None:
    """注册成功前必须通过邀请码校验并标记邀请码已使用。"""
    user_repo = FakeRegisterUserRepo()
    invite_repo = FakeInviteRepo()
    service = AuthService(
        user_repo=user_repo,
        invite_repo=invite_repo,
        token_signer=FakeTokenSigner(),
    )

    result = service.register(
        email="user@example.com",
        password="secret",
        display_name="user",
        invite_code="INVITE-1",
    )

    assert result.email == "user@example.com"
    assert invite_repo.used_code == "INVITE-1"
