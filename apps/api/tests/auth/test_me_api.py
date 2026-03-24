"""验证当前用户接口。"""

from fastapi.testclient import TestClient

from control_tower_api.auth.service import build_default_auth_service
from control_tower_api.main import create_app


def test_me_returns_current_user_profile() -> None:
    """当前用户接口至少要返回 email 和 display_name。"""
    client = TestClient(create_app(auth_service=build_default_auth_service()))

    response = client.get("/api/auth/me")

    assert response.status_code == 200
    assert response.json()["email"] == "owner@example.com"
    assert response.json()["display_name"] == "Owner"
