"""Qwen 适配器骨架。"""

from control_tower_api.model_adapters.base import BaseModelAdapter, ModelStreamChunk


class QwenAdapter(BaseModelAdapter):
    """封装 Qwen provider 的统一调用入口，主要承担多模态步骤。"""

    provider = "qwen"
    model_name = "qwen-vl-max"

    def stream_text(self, prompt: str) -> list[ModelStreamChunk]:
        """在真实 provider 接入前明确保留接口形状。"""
        raise NotImplementedError("Qwen streaming will be implemented in a later task")

    def invoke_text(self, prompt: str) -> str:
        """文本调用保留统一入口，避免上层感知 provider 差异。"""
        raise NotImplementedError("Qwen text invocation will be implemented later")

    def invoke_multimodal(self, prompt: str, images: list[bytes]) -> str:
        """Qwen 多模态能力会在后续接入真实视觉推理逻辑。"""
        raise NotImplementedError("Qwen multimodal invocation will be implemented later")
