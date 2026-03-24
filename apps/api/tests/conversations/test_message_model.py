"""验证 chat-first 会话消息模型的最小结构。"""

from control_tower_api.conversations.models import ConversationMessageRecord


def test_conversation_message_supports_json_content() -> None:
    """会话消息必须支持 JSON 内容，以承载搜索卡片和浏览器卡片。"""
    record = ConversationMessageRecord(
        conversation_id=1,
        role="assistant",
        message_type="search",
        content={"queries": ["官网"]},
    )

    assert record.content["queries"] == ["官网"]
