import unittest
from contextlib import contextmanager
from datetime import datetime, timezone
from unittest.mock import patch

from fastapi.testclient import TestClient

from api.index import app
from core.auth_service import LoginResult
from db.entity.users import UserEntity


class FakeConnection:
    def commit(self) -> None:
        return None

    def rollback(self) -> None:
        return None


@contextmanager
def fake_connection_context():
    yield FakeConnection()


def build_user() -> UserEntity:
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


class FakeAuthService:
    def login(self, *, email: str, password: str) -> LoginResult:
        _ = (email, password)
        return LoginResult(
            access_token="atk_test",
            refresh_token="rtk_test",
            user=build_user(),
        )


class FakeUsersRepository:
    def __init__(self, connection: object) -> None:
        self.connection = connection

    def get_by_id(self, user_id: int) -> UserEntity | None:
        if user_id != 1:
            return None
        return build_user()


class AuthSessionApiTests(unittest.TestCase):
    def test_login_sets_session_cookies_and_session_endpoint_restores_user(self) -> None:
        with (
            patch("api.index.get_connection", fake_connection_context),
            patch("api.index._build_service", return_value=FakeAuthService()),
            patch("api.cookie.get_connection", fake_connection_context),
            patch("api.cookie.UsersRepository", FakeUsersRepository),
        ):
            client = TestClient(app)
            login_response = client.post(
                "/api/auth/login",
                json={"email": "alice@example.com", "password": "Secret-123"},
            )

            self.assertEqual(login_response.status_code, 200)
            set_cookie_headers = login_response.headers.get_list("set-cookie")
            self.assertTrue(
                any("control_tower_session=" in header and "HttpOnly" in header for header in set_cookie_headers)
            )
            self.assertTrue(
                any("control_tower_session_present=1" in header for header in set_cookie_headers)
            )

            session_response = client.get("/api/auth/session")

        self.assertEqual(session_response.status_code, 200)
        payload = session_response.json()
        self.assertEqual(payload["user_id"], 1)
        self.assertEqual(payload["email"], "alice@example.com")
        self.assertEqual(payload["display_name"], "Alice")

    def test_logout_clears_session_cookies(self) -> None:
        with (
            patch("api.index.get_connection", fake_connection_context),
            patch("api.index._build_service", return_value=FakeAuthService()),
        ):
            client = TestClient(app)
            client.post(
                "/api/auth/login",
                json={"email": "alice@example.com", "password": "Secret-123"},
            )

            logout_response = client.post("/api/auth/logout")

        self.assertEqual(logout_response.status_code, 200)
        set_cookie_headers = logout_response.headers.get_list("set-cookie")
        self.assertTrue(any("control_tower_session=" in header and "expires=" in header.lower() for header in set_cookie_headers))
        self.assertTrue(any("control_tower_session_present=" in header and "expires=" in header.lower() for header in set_cookie_headers))

    def test_session_endpoint_returns_401_without_cookie(self) -> None:
        with patch("api.cookie.UsersRepository", FakeUsersRepository):
            client = TestClient(app)
            response = client.get("/api/auth/session")

        self.assertEqual(response.status_code, 401)


if __name__ == "__main__":
    unittest.main()
