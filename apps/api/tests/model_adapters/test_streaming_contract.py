"""验证模型适配器输出的统一 streaming chunk 契约。"""

from control_tower_api.model_adapters.base import BaseModelAdapter, ModelStreamChunk


class FakeAdapter(BaseModelAdapter):
    """用最小假适配器验证抽象基类约束，而不依赖真实 provider。"""

    provider = "fake"
    model_name = "fake-model"

    def stream_text(self, prompt: str) -> list[ModelStreamChunk]:
        """返回两段最小 chunk，模拟 provider 流式输出。"""
        return [
            ModelStreamChunk(
                provider=self.provider,
                model_name=self.model_name,
                delta=prompt[:2],
                is_final=False,
            ),
            ModelStreamChunk(
                provider=self.provider,
                model_name=self.model_name,
                delta="",
                is_final=True,
            ),
        ]

    def invoke_text(self, prompt: str) -> str:
        """返回同步文本结果，满足抽象接口要求。"""
        return prompt

    def invoke_multimodal(self, prompt: str, images: list[bytes]) -> str:
        """返回最小多模态结果，测试并不依赖真实模型推理。"""
        return f"{prompt}:{len(images)}"


def test_adapter_stream_contract() -> None:
    """所有适配器都必须返回统一 chunk 结构，并以 final chunk 收尾。"""
    chunks = list(FakeAdapter().stream_text(prompt="hello"))

    assert chunks[0].delta
    assert chunks[-1].is_final is True
    assert all(isinstance(chunk, ModelStreamChunk) for chunk in chunks)
