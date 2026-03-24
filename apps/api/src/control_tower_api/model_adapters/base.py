"""模型适配层基础抽象。"""

from __future__ import annotations

from abc import ABC, abstractmethod
from typing import Iterable

from pydantic import BaseModel, Field


class ModelStreamChunk(BaseModel):
    """统一描述所有 provider 的流式输出片段。

    前端实时流和 Langfuse 记录都依赖这个统一结构，
    因此不能把 provider 私有字段直接泄漏到上层。
    """

    provider: str
    model_name: str
    delta: str
    is_final: bool
    metadata: dict[str, str] = Field(default_factory=dict)


class BaseModelAdapter(ABC):
    """定义所有模型适配器必须遵守的统一接口。"""

    provider: str
    model_name: str

    @abstractmethod
    def stream_text(self, prompt: str) -> Iterable[ModelStreamChunk]:
        """以统一 chunk 格式输出文本流。"""

    @abstractmethod
    def invoke_text(self, prompt: str) -> str:
        """执行同步文本调用并返回最终文本。"""

    @abstractmethod
    def invoke_multimodal(self, prompt: str, images: list[bytes]) -> str:
        """执行最小多模态调用，供图片/截图分析节点复用。"""


class ModelSelection(BaseModel):
    """表示一次路由决策选出的 provider/model。"""

    provider: str
    model_name: str
    reason: str
