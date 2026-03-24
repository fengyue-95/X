"""Web 工具实现。"""

from __future__ import annotations

from typing import Protocol

from control_tower_api.tools.base import BaseTool


class SearchClient(Protocol):
    """约束搜索客户端最小接口，方便后续替换 HTTP 或 MCP 实现。"""

    def search(self, query: str) -> list[dict[str, str]]:
        """返回搜索结果列表，每条结果至少包含展示所需字段。"""


class WebTool(BaseTool):
    """封装网页搜索和抓取能力。"""

    name = "web"
    capabilities = ["search", "fetch"]
    risk_level = "low"

    def __init__(self, search_client: SearchClient) -> None:
        self._search_client = search_client

    def search(self, query: str) -> list[dict[str, object]]:
        """把搜索流程映射成可被前端直接消费的标签化事件。"""
        query_tags = self._build_query_tags(query)
        events: list[dict[str, object]] = [
            {
                "event_type": "search_query_started",
                "query": query,
                "query_tags": query_tags,
            }
        ]
        for result in self._search_client.search(query):
            events.append(
                {
                    "event_type": "search_result_found",
                    "query": query,
                    "query_tags": query_tags,
                    "title": result["title"],
                    "domain": result["domain"],
                    "summary": result["summary"],
                    "source_type": result.get("source_type", "web"),
                }
            )
        return events

    def _build_query_tags(self, query: str) -> list[str]:
        """把查询词拆成轻量标签，为前端标签卡片提供基础数据。"""
        return [part for part in query.split()[:4] if part]
