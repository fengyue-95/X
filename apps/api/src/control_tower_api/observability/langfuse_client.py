"""Langfuse façade。"""

from __future__ import annotations

from datetime import datetime, timezone


class LangfuseClient:
    """对 Langfuse SDK 做最小包装，先稳定 trace 输入契约。"""

    def __init__(self, enabled: bool) -> None:
        self._enabled = enabled

    def build_trace_payload(
        self,
        *,
        task_id: str,
        run_id: str,
        status: str,
    ) -> dict[str, str | bool]:
        """构造统一 trace 负载，供后续 trace/span 上报复用。"""
        return {
            "task_id": task_id,
            "run_id": run_id,
            "status": status,
            "enabled": self._enabled,
            "timestamp": datetime.now(tz=timezone.utc).isoformat(),
        }
