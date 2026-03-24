"""Qdrant 记忆存储 façade。"""

from __future__ import annotations

from datetime import datetime, timezone
from typing import Any


class QdrantMemoryStore:
    """对 Qdrant 客户端做最小封装，避免业务层直接依赖第三方 SDK。"""

    def __init__(self, client: Any) -> None:
        self._client = client

    def build_payload(
        self,
        *,
        workspace_id: str,
        project_id: str,
        text: str,
    ) -> dict[str, str]:
        """构造带租户元数据的最小向量 payload。"""
        return {
            "workspace_id": workspace_id,
            "project_id": project_id,
            "text": text,
            "created_at": datetime.now(tz=timezone.utc).isoformat(),
        }
