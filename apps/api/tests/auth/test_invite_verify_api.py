"""验证邀请码校验接口。"""

from fastapi.testclient import TestClient

from control_tower_api.auth.service import build_default_auth_service
from control_tower_api.main import create_app


def test_verify_invite_code_returns_valid_flag() -> None:
    """邀请码校验接口必须明确返回 valid 字段。"""
    client = TestClient(create_app(auth_service=build_default_auth_service()))

    response = client.post(
        "/api/auth/invite-codes/verify",
        json={"invite_code": "INVITE-1"},
    )

    assert response.status_code == 200
    assert "valid" in response.json()
