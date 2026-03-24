"""验证 DAG 校验器的最小规则。"""

from control_tower_api.orchestration.dag import DagValidator


def test_dag_validator_rejects_cycle() -> None:
    """出现环依赖时必须直接判定为非法 DAG。"""
    validator = DagValidator()
    result = validator.validate(
        nodes=[
            {"id": "a", "dependency_ids": ["b"]},
            {"id": "b", "dependency_ids": ["a"]},
        ],
    )
    assert result.is_valid is False
