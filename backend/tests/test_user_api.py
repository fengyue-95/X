import unittest
from contextlib import contextmanager
from datetime import datetime, timezone
from unittest.mock import patch

from fastapi.testclient import TestClient

from api.index import app
from db.entity.users import UserEntity


@contextmanager
def fake_connection_context():
    yield object()


class FakeUsersRepositoryFound:
    def __init__(self, connection: object) -> None:
        self.connection = connection

    def get_by_id(self, user_id: int) -> UserEntity | None:
        if user_id != 1:
            return None
        now = datetime.now(timezone.utc)
        return UserEntity(
            id=1,
            email="alice@example.com",
            password_hash="pbkdf2_sha256$dummy",
            display_name="Alice",
            status="active",
            last_login_at=None,
            created_at=now,
            updated_at=now,
        )


class FakeUsersRepositoryMissing:
    def __init__(self, connection: object) -> None:
        self.connection = connection

    def get_by_id(self, user_id: int) -> UserEntity | None:
        _ = user_id
        return None


class UserApiTests(unittest.TestCase):
    def test_user_info_returns_user_payload(self) -> None:
        with (
            patch("api.user.get_connection", fake_connection_context),
            patch("api.user.UsersRepository", FakeUsersRepositoryFound),
        ):
            client = TestClient(app)
            response = client.get("/api/user/info", params={"user_id": 1})

        self.assertEqual(response.status_code, 200)
        payload = response.json()
        self.assertEqual(payload["id"], 1)
        self.assertEqual(payload["username"], "Alice")
        self.assertEqual(payload["email"], "alice@example.com")
        self.assertTrue(payload["is_active"])
        self.assertFalse(payload["is_superuser"])
        self.assertEqual(payload["full_name"], "Alice")

    def test_user_info_returns_404_when_user_missing(self) -> None:
        with (
            patch("api.user.get_connection", fake_connection_context),
            patch("api.user.UsersRepository", FakeUsersRepositoryMissing),
        ):
            client = TestClient(app)
            response = client.get("/api/user/info", params={"user_id": 999})

        self.assertEqual(response.status_code, 404)
        self.assertEqual(response.json()["detail"], "用户不存在。")


if __name__ == "__main__":
    unittest.main()

