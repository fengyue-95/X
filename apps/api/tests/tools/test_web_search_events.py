"""验证 Web 搜索结果事件结构。"""

from control_tower_api.tools.web_tool import WebTool


class FakeSearchClient:
    """返回稳定搜索结果，确保测试不依赖外部网络。"""

    def search(self, query: str) -> list[dict[str, str]]:
        """模拟一个官网搜索命中，用于验证事件字段映射。"""
        return [
            {
                "title": "OpenAI API 文档",
                "domain": "platform.openai.com",
                "summary": "官方 API 文档入口",
                "source_type": "docs",
            }
        ]


def test_web_tool_emits_search_result_events() -> None:
    """搜索流程必须先发 query 事件，再发结果卡片事件。"""
    tool = WebTool(search_client=FakeSearchClient())

    events = list(tool.search("OpenAI API 文档"))

    assert events[0]["event_type"] == "search_query_started"
    assert events[1]["event_type"] == "search_result_found"
    assert "domain" in events[1]
    assert events[1]["query_tags"]
