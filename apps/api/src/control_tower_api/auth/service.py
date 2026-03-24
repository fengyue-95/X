"""认证服务只负责用户校验、邀请码注册与 token 颁发，不掺杂 tenancy 规则。"""

from __future__ import annotations

from dataclasses import dataclass
from datetime import datetime, timedelta, timezone

from control_tower_api.auth.models import InviteCodeRecord, User
from control_tower_api.auth.schemas import AuthUserProfile, InviteCodeVerifyResponse, TokenPair


@dataclass
class InMemoryIssuedTokenPair:
    """表示由内存签名器产生的一对 token。"""

    access_token: str
    refresh_token: str


class InMemoryUserRepo:
    """用内存仓储承载最小认证流程，避免本阶段绑定真实数据库。"""

    def __init__(self) -> None:
        owner = User(
            user_id="user-1",
            email="owner@example.com",
            password="secret",
            display_name="Owner",
        )
        self._users = {owner.email: owner}
        self._current_user = owner

    def get_by_email(self, email: str) -> User | None:
        """按邮箱读取用户。"""
        return self._users.get(email)

    def create_user(self, email: str, password: str, display_name: str) -> User:
        """创建新用户，并把它设为当前用户以便最小 me 流程复用。"""
        user = User(
            user_id=f"user-{len(self._users) + 1}",
            email=email,
            password=password,
            display_name=display_name,
        )
        self._users[email] = user
        self._current_user = user
        return user

    def get_current_user(self) -> User:
        """返回当前用户，占位当前登录态。"""
        return self._current_user

    def set_current_user(self, user: User) -> None:
        """在登录成功后刷新当前用户。"""
        self._current_user = user


class InMemoryInviteRepo:
    """用内存结构承载邀请码校验与使用计数。"""

    def __init__(self) -> None:
        self._codes = {
            "INVITE-1": InviteCodeRecord(
                code="INVITE-1",
                max_uses=3,
                used_count=0,
                status="active",
                expires_at=datetime.now(tz=timezone.utc) + timedelta(days=30),
            )
        }

    def get_by_code(self, code: str) -> InviteCodeRecord | None:
        """按邀请码字符串读取记录。"""
        return self._codes.get(code)

    def mark_used(self, code: str, user_id: str) -> None:
        """递增邀请码使用次数。"""
        invite = self._codes[code]
        self._codes[code] = InviteCodeRecord(
            code=invite.code,
            max_uses=invite.max_uses,
            used_count=invite.used_count + 1,
            status=invite.status,
            expires_at=invite.expires_at,
        )


class InMemoryTokenSigner:
    """用稳定 token 输出代替真实 JWT 签发器。"""

    def issue_for_user(self, user: User) -> InMemoryIssuedTokenPair:
        """基于用户 ID 生成可预测 token。"""
        return InMemoryIssuedTokenPair(
            access_token=f"access-{user.user_id}",
            refresh_token=f"refresh-{user.user_id}",
        )


def build_default_auth_service() -> "AuthService":
    """构造默认认证服务，供 API 与测试复用。"""
    return AuthService(
        user_repo=InMemoryUserRepo(),
        invite_repo=InMemoryInviteRepo(),
        token_signer=InMemoryTokenSigner(),
    )


class AuthService:
    """封装登录、注册、邀请码校验和当前用户查询。"""

    def __init__(self, user_repo, token_signer, invite_repo=None) -> None:
        self._user_repo = user_repo
        self._invite_repo = invite_repo
        self._token_signer = token_signer

    def login(self, email: str, password: str) -> TokenPair:
        """校验邮箱密码，并返回标准 token 对。"""
        user = self._user_repo.get_by_email(email)
        if user is None or user.password != password:
            raise ValueError("invalid credentials")

        issued = self._token_signer.issue_for_user(user)
        if hasattr(self._user_repo, "set_current_user"):
            self._user_repo.set_current_user(user)
        return TokenPair(
            access_token=issued.access_token,
            refresh_token=issued.refresh_token,
        )

    def register(
        self,
        *,
        email: str,
        password: str,
        display_name: str,
        invite_code: str,
    ) -> AuthUserProfile:
        """执行邀请码注册流程，并返回注册后的用户资料。"""
        if self._invite_repo is None:
            raise ValueError("invite repo not configured")
        if self._user_repo.get_by_email(email) is not None:
            raise ValueError("email already registered")

        invite = self._invite_repo.get_by_code(invite_code)
        if invite is None or not self._is_invite_valid(invite):
            raise ValueError("invalid invite code")

        user = self._user_repo.create_user(email=email, password=password, display_name=display_name)
        self._invite_repo.mark_used(invite_code, user.user_id)
        return self._to_user_profile(user)

    def verify_invite_code(self, invite_code: str) -> InviteCodeVerifyResponse:
        """返回邀请码是否可用及剩余次数，供注册页即时校验。"""
        if self._invite_repo is None:
            return InviteCodeVerifyResponse(valid=False, status="disabled", remaining_uses=0)

        invite = self._invite_repo.get_by_code(invite_code)
        if invite is None:
            return InviteCodeVerifyResponse(valid=False, status="missing", remaining_uses=0)

        remaining_uses = max(invite.max_uses - invite.used_count, 0)
        return InviteCodeVerifyResponse(
            valid=self._is_invite_valid(invite),
            status=invite.status,
            remaining_uses=remaining_uses,
        )

    def get_current_user(self) -> AuthUserProfile:
        """返回当前用户资料，占位当前登录态查询。"""
        user = self._user_repo.get_current_user()
        return self._to_user_profile(user)

    def _is_invite_valid(self, invite: InviteCodeRecord) -> bool:
        """统一判断邀请码是否还能继续用于注册。"""
        if invite.status != "active":
            return False
        if invite.used_count >= invite.max_uses:
            return False
        if invite.expires_at is not None and invite.expires_at <= datetime.now(tz=timezone.utc):
            return False
        return True

    def _to_user_profile(self, user) -> AuthUserProfile:
        """把不同仓储返回的用户对象统一映射成 API 层资料模型。"""
        return AuthUserProfile(
            user_id=user.user_id,
            email=user.email,
            display_name=user.display_name or user.email.split("@")[0],
        )
