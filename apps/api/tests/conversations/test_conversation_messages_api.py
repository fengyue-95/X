"""验证会话消息接口。"""

from fastapi.testclient import TestClient

from control_tower_api.main import create_app


def test_post_message_returns_message_and_task_payload() -> None:
    """发送消息接口必须返回消息对象和创建出的 task bundle。"""
    client = TestClient(create_app())

    response = client.post(
        "/api/conversations/1/messages",
        json={"text": "hello"},
    )

    assert response.status_code == 201
    assert response.json()["message"]["role"] == "user"
    assert response.json()["task"]["task"]["status"] == "created"
