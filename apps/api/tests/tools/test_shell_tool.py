"""验证 Shell 工具与沙盒适配器的最小契约。"""

from control_tower_api.sandbox.base import BaseSandboxAdapter, SandboxCommandResult
from control_tower_api.tools.shell_tool import ShellTool


class FakeSandboxAdapter(BaseSandboxAdapter):
    """用受控结果替代真实系统命令，确保测试只关注工具层封装。"""

    def run_command(
        self,
        *,
        command: list[str],
        working_directory: str | None = None,
    ) -> SandboxCommandResult:
        """返回固定 stdout/stderr 和 exit code，模拟命令执行完成。"""
        return SandboxCommandResult(
            exit_code=0,
            stdout="hello\n",
            stderr="",
            stream_chunks=["hello\n"],
        )


def test_shell_tool_streams_stdout() -> None:
    """ShellTool 必须把沙盒输出透传为统一执行结果。"""
    tool = ShellTool(sandbox=FakeSandboxAdapter())

    result = tool.execute(command=["echo", "hello"])

    assert result.exit_code == 0
    assert "hello" in "".join(result.stream_chunks)
