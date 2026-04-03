from __future__ import annotations

import base64
import hashlib
import hmac
import os
import secrets
from dataclasses import dataclass
from datetime import datetime, timezone
from typing import Protocol

from db.entity.invite_codes import InviteCodeEntity
from db.entity.users import UserEntity


PBKDF2_ALGORITHM = "sha256"
PBKDF2_ITERATIONS = 390000


class UsersRepositoryProtocol(Protocol):
    def get_by_email(self, email: str) -> UserEntity | None: ...

    def create(self, email: str, password_hash: str, display_name: str) -> UserEntity: ...

    def touch_last_login(self, user_id: int) -> None: ...


class InviteCodesRepositoryProtocol(Protocol):
    def get_by_code(self, code: str, for_update: bool = False) -> InviteCodeEntity | None: ...

    def increment_used_count(self, invite_code_id: int) -> InviteCodeEntity | None: ...


class InviteCodeUsagesRepositoryProtocol(Protocol):
    def create(self, invite_code_id: int, user_id: int) -> object: ...


@dataclass(slots=True)
class InviteCodeVerificationResult:
    valid: bool
    status: str
    remaining_uses: int


@dataclass(slots=True)
class LoginResult:
    access_token: str
    refresh_token: str
    user: UserEntity


class AuthServiceError(Exception):
    def __init__(self, detail: str, status_code: int) -> None:
        super().__init__(detail)
        self.detail = detail
        self.status_code = status_code


class InvalidCredentialsError(AuthServiceError):
    def __init__(self) -> None:
        super().__init__(detail="邮箱或密码错误。", status_code=401)


class UserDisabledError(AuthServiceError):
    def __init__(self) -> None:
        super().__init__(detail="当前账号不可登录。", status_code=403)


class UserAlreadyExistsError(AuthServiceError):
    def __init__(self) -> None:
        super().__init__(detail="邮箱已注册。", status_code=409)


class InviteCodeNotUsableError(AuthServiceError):
    def __init__(self, status: str) -> None:
        if status == "missing":
            detail = "邀请码不存在。"
        elif status == "expired":
            detail = "邀请码已过期。"
        elif status == "disabled":
            detail = "邀请码不可用。"
        elif status == "exhausted":
            detail = "邀请码已用尽。"
        else:
            detail = "邀请码不可用。"
        super().__init__(detail=detail, status_code=400)


class AuthService:
    def __init__(
        self,
        users_repo: UsersRepositoryProtocol,
        invite_codes_repo: InviteCodesRepositoryProtocol,
        invite_code_usages_repo: InviteCodeUsagesRepositoryProtocol,
    ) -> None:
        self.users_repo = users_repo
        self.invite_codes_repo = invite_codes_repo
        self.invite_code_usages_repo = invite_code_usages_repo

    @staticmethod
    def hash_password(password: str) -> str:
        salt = os.urandom(16)
        digest = hashlib.pbkdf2_hmac(
            PBKDF2_ALGORITHM,
            password.encode("utf-8"),
            salt,
            PBKDF2_ITERATIONS,
        )
        salt_part = base64.b64encode(salt).decode("ascii")
        digest_part = base64.b64encode(digest).decode("ascii")
        return f"pbkdf2_sha256${PBKDF2_ITERATIONS}${salt_part}${digest_part}"

    @staticmethod
    def verify_password(password: str, password_hash: str) -> bool:
        try:
            algorithm, rounds_text, salt_part, digest_part = password_hash.split("$", 3)
        except ValueError:
            return False

        if algorithm != "pbkdf2_sha256":
            return False

        try:
            rounds = int(rounds_text)
            salt = base64.b64decode(salt_part.encode("ascii"))
            expected_digest = base64.b64decode(digest_part.encode("ascii"))
        except (ValueError, TypeError):
            return False

        actual_digest = hashlib.pbkdf2_hmac(
            PBKDF2_ALGORITHM,
            password.encode("utf-8"),
            salt,
            rounds,
        )
        return hmac.compare_digest(actual_digest, expected_digest)

    def register(
        self,
        *,
        display_name: str,
        email: str,
        password: str,
        invite_code: str,
    ) -> UserEntity:
        normalized_email = email.strip().lower()
        normalized_invite_code = invite_code.strip()

        if self.users_repo.get_by_email(normalized_email) is not None:
            raise UserAlreadyExistsError()

        invite_code_entity = self.invite_codes_repo.get_by_code(
            normalized_invite_code,
            for_update=True,
        )
        verification = self._verify_invite_entity(invite_code_entity)
        if not verification.valid:
            raise InviteCodeNotUsableError(verification.status)

        try:
            created_user = self.users_repo.create(
                email=normalized_email,
                password_hash=self.hash_password(password),
                display_name=display_name.strip(),
            )
        except Exception as exc:
            if getattr(exc, "sqlstate", None) == "23505":
                raise UserAlreadyExistsError() from exc
            raise

        self.invite_code_usages_repo.create(
            invite_code_id=invite_code_entity.id,
            user_id=created_user.id,
        )
        self.invite_codes_repo.increment_used_count(invite_code_entity.id)
        return created_user

    def login(self, *, email: str, password: str) -> LoginResult:
        normalized_email = email.strip().lower()
        user = self.users_repo.get_by_email(normalized_email)

        if user is None:
            raise InvalidCredentialsError()
        if user.status != "active":
            raise UserDisabledError()
        if not self.verify_password(password, user.password_hash):
            raise InvalidCredentialsError()

        self.users_repo.touch_last_login(user.id)
        return LoginResult(
            access_token=self._generate_token(prefix="atk"),
            refresh_token=self._generate_token(prefix="rtk"),
            user=user,
        )

    def verify_invite_code(self, invite_code: str) -> InviteCodeVerificationResult:
        normalized_invite_code = invite_code.strip()
        invite_code_entity = self.invite_codes_repo.get_by_code(normalized_invite_code)
        return self._verify_invite_entity(invite_code_entity)

    def _verify_invite_entity(
        self,
        invite_code_entity: InviteCodeEntity | None,
    ) -> InviteCodeVerificationResult:
        if invite_code_entity is None:
            return InviteCodeVerificationResult(
                valid=False,
                status="missing",
                remaining_uses=0,
            )

        if invite_code_entity.status != "active":
            return InviteCodeVerificationResult(
                valid=False,
                status=invite_code_entity.status,
                remaining_uses=0,
            )

        now = datetime.now(timezone.utc)
        if invite_code_entity.expires_at is not None and invite_code_entity.expires_at <= now:
            return InviteCodeVerificationResult(
                valid=False,
                status="expired",
                remaining_uses=0,
            )

        remaining_uses = invite_code_entity.max_uses - invite_code_entity.used_count
        if remaining_uses <= 0:
            return InviteCodeVerificationResult(
                valid=False,
                status="exhausted",
                remaining_uses=0,
            )

        return InviteCodeVerificationResult(
            valid=True,
            status="active",
            remaining_uses=remaining_uses,
        )

    @staticmethod
    def _generate_token(*, prefix: str) -> str:
        return f"{prefix}_{secrets.token_urlsafe(32)}"
