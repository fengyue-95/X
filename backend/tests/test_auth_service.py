import unittest
from datetime import datetime, timedelta, timezone

from core.auth_service import (
    AuthService,
    InvalidCredentialsError,
    InviteCodeNotUsableError,
)
from db.entity.invite_codes import InviteCodeEntity
from db.entity.invite_code_usages import InviteCodeUsageEntity
from db.entity.users import UserEntity


def now_utc() -> datetime:
    return datetime.now(timezone.utc)


class FakeUsersRepository:
    def __init__(self) -> None:
        self._users: list[UserEntity] = []
        self._next_id = 1
        self.last_touched_user_id: int | None = None

    def get_by_email(self, email: str) -> UserEntity | None:
        return next((user for user in self._users if user.email == email), None)

    def create(self, email: str, password_hash: str, display_name: str) -> UserEntity:
        created = now_utc()
        user = UserEntity(
            id=self._next_id,
            email=email,
            password_hash=password_hash,
            display_name=display_name,
            status="active",
            last_login_at=None,
            created_at=created,
            updated_at=created,
        )
        self._next_id += 1
        self._users.append(user)
        return user

    def touch_last_login(self, user_id: int) -> None:
        self.last_touched_user_id = user_id


class FakeInviteCodesRepository:
    def __init__(self, invite_codes: list[InviteCodeEntity]) -> None:
        self._invite_codes = {item.code: item for item in invite_codes}

    def get_by_code(self, code: str, for_update: bool = False) -> InviteCodeEntity | None:
        _ = for_update
        return self._invite_codes.get(code)

    def increment_used_count(self, invite_code_id: int) -> InviteCodeEntity | None:
        for invite_code in self._invite_codes.values():
            if invite_code.id == invite_code_id:
                invite_code.used_count += 1
                return invite_code
        return None


class FakeInviteCodeUsagesRepository:
    def __init__(self) -> None:
        self._next_id = 1
        self.created_items: list[InviteCodeUsageEntity] = []

    def create(self, invite_code_id: int, user_id: int) -> InviteCodeUsageEntity:
        usage = InviteCodeUsageEntity(
            id=self._next_id,
            invite_code_id=invite_code_id,
            user_id=user_id,
            used_at=now_utc(),
        )
        self._next_id += 1
        self.created_items.append(usage)
        return usage


class AuthServiceTests(unittest.TestCase):
    def test_register_success_records_usage_and_increments_invite_count(self) -> None:
        invite_code = InviteCodeEntity(
            id=1,
            code="INVITE-1",
            purpose="register",
            status="active",
            max_uses=2,
            used_count=0,
            expires_at=now_utc() + timedelta(days=1),
            created_by=None,
            created_at=now_utc(),
            updated_at=now_utc(),
        )
        users_repo = FakeUsersRepository()
        invites_repo = FakeInviteCodesRepository([invite_code])
        usages_repo = FakeInviteCodeUsagesRepository()
        service = AuthService(users_repo, invites_repo, usages_repo)

        created_user = service.register(
            display_name="Alice",
            email="alice@example.com",
            password="Secret-123",
            invite_code="INVITE-1",
        )

        self.assertEqual(created_user.email, "alice@example.com")
        self.assertEqual(invite_code.used_count, 1)
        self.assertEqual(len(usages_repo.created_items), 1)
        self.assertTrue(created_user.password_hash.startswith("pbkdf2_sha256$"))

    def test_register_raises_when_invite_code_is_not_usable(self) -> None:
        invite_code = InviteCodeEntity(
            id=2,
            code="INVITE-2",
            purpose="register",
            status="disabled",
            max_uses=1,
            used_count=0,
            expires_at=None,
            created_by=None,
            created_at=now_utc(),
            updated_at=now_utc(),
        )
        service = AuthService(
            FakeUsersRepository(),
            FakeInviteCodesRepository([invite_code]),
            FakeInviteCodeUsagesRepository(),
        )

        with self.assertRaises(InviteCodeNotUsableError):
            service.register(
                display_name="Bob",
                email="bob@example.com",
                password="Secret-123",
                invite_code="INVITE-2",
            )

    def test_login_success_updates_last_login(self) -> None:
        users_repo = FakeUsersRepository()
        invites_repo = FakeInviteCodesRepository([])
        usages_repo = FakeInviteCodeUsagesRepository()
        service = AuthService(users_repo, invites_repo, usages_repo)

        user = users_repo.create(
            email="carol@example.com",
            password_hash=service.hash_password("Secret-123"),
            display_name="Carol",
        )

        login_result = service.login(email="carol@example.com", password="Secret-123")

        self.assertEqual(login_result.user.email, "carol@example.com")
        self.assertIsNotNone(login_result.access_token)
        self.assertIsNotNone(login_result.refresh_token)
        self.assertEqual(users_repo.last_touched_user_id, user.id)

    def test_login_raises_for_wrong_password(self) -> None:
        users_repo = FakeUsersRepository()
        service = AuthService(
            users_repo,
            FakeInviteCodesRepository([]),
            FakeInviteCodeUsagesRepository(),
        )
        users_repo.create(
            email="dave@example.com",
            password_hash=service.hash_password("Secret-123"),
            display_name="Dave",
        )

        with self.assertRaises(InvalidCredentialsError):
            service.login(email="dave@example.com", password="bad-pass")

    def test_verify_invite_code_returns_remaining_uses(self) -> None:
        invite_code = InviteCodeEntity(
            id=3,
            code="INVITE-3",
            purpose="register",
            status="active",
            max_uses=3,
            used_count=1,
            expires_at=now_utc() + timedelta(days=1),
            created_by=None,
            created_at=now_utc(),
            updated_at=now_utc(),
        )
        service = AuthService(
            FakeUsersRepository(),
            FakeInviteCodesRepository([invite_code]),
            FakeInviteCodeUsagesRepository(),
        )

        verification = service.verify_invite_code("INVITE-3")

        self.assertTrue(verification.valid)
        self.assertEqual(verification.status, "active")
        self.assertEqual(verification.remaining_uses, 2)


if __name__ == "__main__":
    unittest.main()
