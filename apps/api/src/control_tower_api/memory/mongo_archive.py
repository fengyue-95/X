"""Mongo 原始资料归档 façade。"""

from __future__ import annotations

from datetime import datetime, timezone
from typing import Any


class MongoRawArchive:
    """负责封装网页原文、截图结果等原始材料的归档结构。"""

    def __init__(self, collection: Any) -> None:
        self._collection = collection

    def build_document(
        self,
        *,
        kind: str,
        task_id: str,
        content: dict[str, Any],
    ) -> dict[str, Any]:
        """构造统一原始资料文档，后续可直接交给 Mongo 集合写入。"""
        return {
            "kind": kind,
            "task_id": task_id,
            "content": content,
            "created_at": datetime.now(tz=timezone.utc).isoformat(),
        }
