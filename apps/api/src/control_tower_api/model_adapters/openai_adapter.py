"""OpenAI 适配器骨架。"""

from control_tower_api.model_adapters.base import BaseModelAdapter, ModelStreamChunk


class OpenAIAdapter(BaseModelAdapter):
    """封装 OpenAI provider 的统一调用入口。

    当前阶段先稳定接口，等真实凭据和 SDK 接入后再补完整实现。
    """

    provider = "openai"
    model_name = "gpt-5"

    def stream_text(self, prompt: str) -> list[ModelStreamChunk]:
        """在真实 provider 接入前明确保留接口形状。"""
        raise NotImplementedError("OpenAI streaming will be implemented in a later task")

    def invoke_text(self, prompt: str) -> str:
        """在真实 provider 接入前明确保留接口形状。"""
        raise NotImplementedError("OpenAI text invocation will be implemented later")

    def invoke_multimodal(self, prompt: str, images: list[bytes]) -> str:
        """在真实 provider 接入前明确保留接口形状。"""
        raise NotImplementedError("OpenAI multimodal invocation will be implemented later")
