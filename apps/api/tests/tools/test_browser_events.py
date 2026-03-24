"""验证浏览器观察事件结构。"""

from control_tower_api.tools.browser_tool import BrowserTool, BrowserObservation


class FakeBrowserRunner:
    """返回受控浏览器观察结果，避免测试依赖真实浏览器驱动。"""

    def observe(self, url: str) -> BrowserObservation:
        """模拟一次打开页面后的标题、动作和截图产出。"""
        return BrowserObservation(
            url=url,
            title="Example Domain",
            snapshot_path="/tmp/example.png",
            actions=[{"event_type": "browser_action_recorded", "action": "open"}],
        )


def test_browser_tool_emits_snapshot_and_action_events() -> None:
    """浏览器观察至少要产出会话开始、动作记录和快照事件。"""
    tool = BrowserTool(browser_runner=FakeBrowserRunner())

    events = list(tool.observe(url="https://example.com"))

    assert {event["event_type"] for event in events} >= {
        "browser_session_started",
        "browser_snapshot_created",
        "browser_action_recorded",
    }
