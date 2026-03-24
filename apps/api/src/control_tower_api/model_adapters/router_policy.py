"""模型路由策略实现。"""

from control_tower_api.model_adapters.base import ModelSelection


class ModelRoutingPolicy:
    """根据角色、风险和多模态需求选择合适模型池。

    当前策略先实现最关键的产品约束：
    - Planner / Critic 不能默认落到本地小模型
    - 多模态步骤优先走 Qwen
    - 低风险摘要类步骤允许使用 Ollama
    """

    def select(
        self,
        *,
        role: str,
        requires_multimodal: bool,
        risk_level: str,
    ) -> ModelSelection:
        """返回当前步骤推荐的 provider/model 组合。"""
        normalized_role = role.lower()
        normalized_risk = risk_level.lower()

        if requires_multimodal:
            return ModelSelection(
                provider="qwen",
                model_name="qwen-vl-max",
                reason="多模态步骤优先使用 Qwen 视觉能力池",
            )

        if normalized_role in {"planner", "critic"} or normalized_risk in {
            "high",
            "critical",
        }:
            provider = "openai" if normalized_role == "planner" else "deepseek"
            model_name = "gpt-5" if provider == "openai" else "deepseek-reasoner"
            return ModelSelection(
                provider=provider,
                model_name=model_name,
                reason="高风险或关键决策步骤必须使用强推理模型",
            )

        if normalized_risk == "low":
            return ModelSelection(
                provider="ollama",
                model_name="qwen2.5:7b",
                reason="低风险步骤优先下沉到本地小模型以节省成本",
            )

        return ModelSelection(
            provider="deepseek",
            model_name="deepseek-chat",
            reason="默认文本执行步骤使用中高强度推理模型",
        )
