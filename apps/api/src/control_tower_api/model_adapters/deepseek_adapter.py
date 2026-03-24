"""DeepSeek 适配器骨架。"""

from control_tower_api.model_adapters.base import BaseModelAdapter, ModelStreamChunk


class DeepSeekAdapter(BaseModelAdapter):
    """封装 DeepSeek provider 的统一调用入口。"""

    provider = "deepseek"
    model_name = "deepseek-reasoner"

    def stream_text(self, prompt: str) -> list[ModelStreamChunk]:
        """在真实 provider 接入前明确保留接口形状。"""
        raise NotImplementedError("DeepSeek streaming will be implemented in a later task")

    def invoke_text(self, prompt: str) -> str:
        """在真实 provider 接入前明确保留接口形状。"""
        raise NotImplementedError("DeepSeek text invocation will be implemented later")

    def invoke_multimodal(self, prompt: str, images: list[bytes]) -> str:
        """DeepSeek 当前不承担多模态主路径，因此先保留统一接口。"""
        raise NotImplementedError("DeepSeek multimodal invocation will be implemented later")
