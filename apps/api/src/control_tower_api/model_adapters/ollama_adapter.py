"""Ollama 适配器骨架。"""

from control_tower_api.model_adapters.base import BaseModelAdapter, ModelStreamChunk


class OllamaAdapter(BaseModelAdapter):
    """封装本地小模型入口，服务低风险低成本步骤。"""

    provider = "ollama"
    model_name = "qwen2.5:7b"

    def stream_text(self, prompt: str) -> list[ModelStreamChunk]:
        """在真实 provider 接入前明确保留接口形状。"""
        raise NotImplementedError("Ollama streaming will be implemented in a later task")

    def invoke_text(self, prompt: str) -> str:
        """在真实 provider 接入前明确保留接口形状。"""
        raise NotImplementedError("Ollama text invocation will be implemented later")

    def invoke_multimodal(self, prompt: str, images: list[bytes]) -> str:
        """Ollama 在当前策略里不是多模态主力，因此先保留统一接口。"""
        raise NotImplementedError("Ollama multimodal invocation will be implemented later")
