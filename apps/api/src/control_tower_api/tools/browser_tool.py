"""浏览器工具实现。"""

from __future__ import annotations

from typing import Protocol

from pydantic import BaseModel, Field

from control_tower_api.tools.base import BaseTool


class BrowserObservation(BaseModel):
    """表示一次浏览器观察返回的结构化结果。"""

    url: str
    title: str
    snapshot_path: str
    actions: list[dict[str, str]] = Field(default_factory=list)


class BrowserRunner(Protocol):
    """约束浏览器执行器最小接口，便于后续切换真实 Playwright/MCP 实现。"""

    def observe(self, url: str) -> BrowserObservation:
        """打开页面并返回结构化观察结果。"""


class BrowserTool(BaseTool):
    """把浏览器观察映射成统一事件流，供任务详情页右侧面板消费。"""

    name = "browser"
    capabilities = ["observe", "snapshot", "action"]
    risk_level = "medium"

    def __init__(self, browser_runner: BrowserRunner) -> None:
        self._browser_runner = browser_runner

    def observe(self, url: str) -> list[dict[str, str]]:
        """返回浏览器会话开始、动作和快照等事件。"""
        observation = self._browser_runner.observe(url)
        events: list[dict[str, str]] = [
            {
                "event_type": "browser_session_started",
                "url": observation.url,
                "title": observation.title,
            }
        ]
        events.extend(observation.actions)
        events.append(
            {
                "event_type": "browser_snapshot_created",
                "url": observation.url,
                "title": observation.title,
                "snapshot_path": observation.snapshot_path,
            }
        )
        return events
