"""验证工具注册中心暴露的声明信息。"""

from control_tower_api.tools.registry import ToolRegistry
from control_tower_api.tools.web_tool import WebTool


class FakeSearchClient:
    """提供最小搜索客户端，避免注册测试依赖真实网络。"""

    def search(self, query: str) -> list[dict[str, str]]:
        """返回空结果即可，因为本测试只验证工具声明信息。"""
        return []


def test_tool_registry_exposes_web_tool_capabilities() -> None:
    """注册中心必须能读取 WebTool 的 capability 和风险级别。"""
    registry = ToolRegistry()
    registry.register(WebTool(search_client=FakeSearchClient()))

    tool = registry.get("web")

    assert tool.capabilities == ["search", "fetch"]
    assert tool.risk_level == "low"
