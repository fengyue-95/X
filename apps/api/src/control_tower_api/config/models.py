"""主推理模型路由配置。"""

from pydantic import BaseModel


class ModelSlotSettings(BaseModel):
    """表示某类模型槽位的 provider 与 model 配置。"""

    provider: str
    model: str


class ModelRoutingSettings(BaseModel):
    """集中定义 planner / critic / multimodal / lightweight 的默认模型。"""

    planner: ModelSlotSettings = ModelSlotSettings(provider="openai", model="gpt-5")
    critic: ModelSlotSettings = ModelSlotSettings(
        provider="deepseek",
        model="deepseek-reasoner",
    )
    multimodal: ModelSlotSettings = ModelSlotSettings(
        provider="qwen",
        model="qwen-vl-max",
    )
    lightweight: ModelSlotSettings = ModelSlotSettings(
        provider="ollama",
        model="qwen2.5:7b",
    )
