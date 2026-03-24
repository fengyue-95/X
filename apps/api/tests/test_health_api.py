"""验证后端应用工厂和最小健康检查接口。"""

from fastapi.testclient import TestClient

from control_tower_api.main import create_app


def test_health_endpoint_returns_ok() -> None:
    """健康检查接口必须稳定返回最小可观测状态。"""
    client = TestClient(create_app())
    response = client.get("/health")
    assert response.status_code == 200
    assert response.json() == {"status": "ok"}
