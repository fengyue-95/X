"""验证 Qdrant 记忆存储的最小 payload 契约。"""

from control_tower_api.memory.qdrant_store import QdrantMemoryStore


class FakeQdrantClient:
    """占位客户端，当前测试只验证 payload 结构，不发真实请求。"""

    pass


def test_qdrant_store_attaches_tenant_metadata() -> None:
    """写入记忆时必须始终带上 workspace/project 元数据。"""
    store = QdrantMemoryStore(FakeQdrantClient())

    payload = store.build_payload(
        workspace_id="ws-1",
        project_id="p-1",
        text="搜索摘要",
    )

    assert payload["workspace_id"] == "ws-1"
    assert payload["project_id"] == "p-1"
    assert payload["text"] == "搜索摘要"
