"""验证 Langfuse façade 的最小 trace 契约。"""

from control_tower_api.observability.langfuse_client import LangfuseClient


def test_langfuse_client_builds_trace_payload() -> None:
    """构建 trace 负载时必须保留 task/run/status 三个核心字段。"""
    client = LangfuseClient(enabled=False)

    payload = client.build_trace_payload(
        task_id="task-1",
        run_id="run-1",
        status="completed",
    )

    assert payload["task_id"] == "task-1"
    assert payload["run_id"] == "run-1"
    assert payload["status"] == "completed"
