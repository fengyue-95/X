"""工具注册中心。"""

from control_tower_api.tools.base import BaseTool


class ToolRegistry:
    """集中管理工具注册与查询，避免业务层手写 provider 映射。"""

    def __init__(self) -> None:
        self._tools: dict[str, BaseTool] = {}

    def register(self, tool: BaseTool) -> None:
        """按工具名注册实例，后注册的同名工具会覆盖旧实现。"""
        self._tools[tool.name] = tool

    def get(self, name: str) -> BaseTool:
        """读取指定工具，缺失时抛出 KeyError 以便调用方显式处理。"""
        return self._tools[name]
