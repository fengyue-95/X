"""DAG 结构校验逻辑。"""

from dataclasses import dataclass


@dataclass(slots=True)
class DagValidationResult:
    """统一返回 DAG 校验结果，避免上层自己解释布尔值。"""

    is_valid: bool


class DagValidator:
    """负责校验节点依赖是否形成闭环。"""

    def validate(self, nodes: list[dict]) -> DagValidationResult:
        """对给定节点集合执行最小环检测。"""
        graph = {node["id"]: node.get("dependency_ids", []) for node in nodes}
        visiting: set[str] = set()
        visited: set[str] = set()

        def dfs(node_id: str) -> bool:
            if node_id in visiting:
                return False
            if node_id in visited:
                return True

            visiting.add(node_id)
            for dependency in graph.get(node_id, []):
                if dependency in graph and not dfs(dependency):
                    return False
            visiting.remove(node_id)
            visited.add(node_id)
            return True

        is_valid = all(dfs(node_id) for node_id in graph)
        return DagValidationResult(is_valid=is_valid)
