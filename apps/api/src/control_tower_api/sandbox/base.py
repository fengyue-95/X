"""沙盒层基础抽象。"""

from __future__ import annotations

from abc import ABC, abstractmethod

from pydantic import BaseModel, Field


class SandboxCommandResult(BaseModel):
    """统一描述沙盒命令执行结果。"""

    exit_code: int
    stdout: str = ""
    stderr: str = ""
    stream_chunks: list[str] = Field(default_factory=list)


class BaseSandboxAdapter(ABC):
    """定义沙盒适配器统一接口，避免工具层感知底层实现差异。"""

    @abstractmethod
    def run_command(
        self,
        *,
        command: list[str],
        working_directory: str | None = None,
    ) -> SandboxCommandResult:
        """执行受控命令并返回统一结果。"""
