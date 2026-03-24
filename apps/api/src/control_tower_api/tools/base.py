"""工具层基础抽象。"""

from __future__ import annotations

from abc import ABC
from typing import Any

from pydantic import BaseModel, Field


class ToolExecutionResult(BaseModel):
    """统一描述工具执行结果，避免每个工具返回不同格式。"""

    status: str
    exit_code: int | None = None
    stream_chunks: list[str] = Field(default_factory=list)
    artifacts: list[dict[str, Any]] = Field(default_factory=list)
    emitted_events: list[dict[str, Any]] = Field(default_factory=list)


class BaseTool(ABC):
    """定义所有工具共享的声明字段。"""

    name: str
    capabilities: list[str]
    risk_level: str
