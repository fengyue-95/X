"""验证 chat-first 会话消息接口的最小闭环。"""

from fastapi.testclient import TestClient

from control_tower_api.main import create_app


def test_post_conversation_message_returns_message_and_task() -> None:
    """发送一条会话消息后，接口必须返回消息载荷和最小 task/run 结果。"""
    client = TestClient(create_app())

    response = client.post(
        "/api/conversations/1/messages",
        json={"text": "调研官网"},
    )

    assert response.status_code == 201
    assert response.json()["message"]["message_type"] == "text"
    assert response.json()["task"]["task"]["status"] == "created"
