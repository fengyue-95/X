"""文件工具定义。"""

from pathlib import Path

from control_tower_api.tools.base import BaseTool, ToolExecutionResult


class FileTool(BaseTool):
    """提供最小文件读取入口，为后续产物管理和代码修改步骤复用。"""

    name = "file"
    capabilities = ["read", "write"]
    risk_level = "medium"

    def read_text(self, path: str) -> ToolExecutionResult:
        """读取文本文件并返回统一执行结果。"""
        content = Path(path).read_text(encoding="utf-8")
        return ToolExecutionResult(
            status="succeeded",
            artifacts=[{"path": path, "content": content}],
        )
