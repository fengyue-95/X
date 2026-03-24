"""进程级沙盒适配器。"""

from __future__ import annotations

import subprocess
from typing import Callable

from control_tower_api.sandbox.base import BaseSandboxAdapter, SandboxCommandResult


class ProcessSandboxAdapter(BaseSandboxAdapter):
    """开发环境默认使用的进程级沙盒。

    当前实现只提供最小可替换执行入口，后续再叠加目录限制、
    环境变量白名单、超时和命令白名单。
    """

    def __init__(
        self,
        runner: Callable[..., SandboxCommandResult] | None = None,
    ) -> None:
        self._runner = runner or self._run_locally

    def run_command(
        self,
        *,
        command: list[str],
        working_directory: str | None = None,
    ) -> SandboxCommandResult:
        """执行命令并返回统一结构。"""
        return self._runner(
            command=command,
            working_directory=working_directory,
        )

    def _run_locally(
        self,
        *,
        command: list[str],
        working_directory: str | None = None,
    ) -> SandboxCommandResult:
        """用本地子进程执行命令，作为开发期默认行为。"""
        completed = subprocess.run(
            command,
            cwd=working_directory,
            capture_output=True,
            text=True,
            check=False,
        )
        stream_chunks = [chunk for chunk in [completed.stdout, completed.stderr] if chunk]
        return SandboxCommandResult(
            exit_code=completed.returncode,
            stdout=completed.stdout,
            stderr=completed.stderr,
            stream_chunks=stream_chunks,
        )
