"""Shell 工具实现。"""

from control_tower_api.sandbox.base import BaseSandboxAdapter
from control_tower_api.tools.base import BaseTool, ToolExecutionResult


class ShellTool(BaseTool):
    """把命令执行统一收敛到沙盒适配器，而不是直接调用系统命令。"""

    name = "shell"
    capabilities = ["execute", "stream"]
    risk_level = "high"

    def __init__(self, sandbox: BaseSandboxAdapter) -> None:
        self._sandbox = sandbox

    def execute(
        self,
        *,
        command: list[str],
        working_directory: str | None = None,
    ) -> ToolExecutionResult:
        """执行受控命令，并把沙盒结果映射成统一工具结果。"""
        sandbox_result = self._sandbox.run_command(
            command=command,
            working_directory=working_directory,
        )
        return ToolExecutionResult(
            status="succeeded" if sandbox_result.exit_code == 0 else "failed",
            exit_code=sandbox_result.exit_code,
            stream_chunks=sandbox_result.stream_chunks,
            emitted_events=[
                {"event_type": "shell_command_started", "command": command},
                {
                    "event_type": "shell_command_finished",
                    "command": command,
                    "exit_code": sandbox_result.exit_code,
                },
            ],
        )
