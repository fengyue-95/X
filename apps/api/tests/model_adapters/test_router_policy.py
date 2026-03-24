"""验证模型路由策略的关键约束。"""

from control_tower_api.model_adapters.router_policy import ModelRoutingPolicy


def test_planner_prefers_strong_reasoning_model() -> None:
    """高风险规划步骤不能默认落到本地小模型。"""
    policy = ModelRoutingPolicy()

    selected = policy.select(
        role="planner",
        requires_multimodal=False,
        risk_level="high",
    )

    assert selected.provider in {"openai", "deepseek"}


def test_multimodal_step_prefers_qwen() -> None:
    """需要视觉理解时，路由策略必须优先选择 Qwen 能力池。"""
    policy = ModelRoutingPolicy()

    selected = policy.select(
        role="researcher",
        requires_multimodal=True,
        risk_level="medium",
    )

    assert selected.provider == "qwen"


def test_low_risk_summary_can_use_ollama() -> None:
    """低风险摘要类步骤可以下沉到 Ollama 以节省成本。"""
    policy = ModelRoutingPolicy()

    selected = policy.select(
        role="summarizer",
        requires_multimodal=False,
        risk_level="low",
    )

    assert selected.provider == "ollama"
