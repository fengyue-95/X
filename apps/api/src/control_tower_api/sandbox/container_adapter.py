"""容器级沙盒适配器骨架。"""

from control_tower_api.sandbox.base import BaseSandboxAdapter, SandboxCommandResult


class ContainerSandboxAdapter(BaseSandboxAdapter):
    """生产环境默认容器沙盒入口。

    当前阶段先固定统一接口，等真正接入 Docker/远程 worker 时再补实现。
    """

    def run_command(
        self,
        *,
        command: list[str],
        working_directory: str | None = None,
    ) -> SandboxCommandResult:
        """保留稳定接口，避免上层提前耦合未来容器实现细节。"""
        raise NotImplementedError("Container sandbox execution will be implemented later")
