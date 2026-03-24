"""内存事件总线实现。"""

from __future__ import annotations

from collections import defaultdict
from queue import Empty, Queue
from typing import Callable

from control_tower_api.realtime.event_types import TaskEvent


class TaskEventStream:
    """表示单个 task 的事件流订阅句柄。

    该对象同时保存订阅时的历史快照和后续增量队列，
    便于 WebSocket 在连接建立后先回放历史，再消费新事件。
    """

    def __init__(self, task_id: str, history: list[TaskEvent]) -> None:
        self.task_id = task_id
        self._history = list(history)
        self._queue: Queue[TaskEvent] = Queue()

    def push(self, event: TaskEvent) -> None:
        """把新事件压入当前订阅队列。"""
        self._queue.put_nowait(event)

    def replay_history(self) -> list[TaskEvent]:
        """返回订阅建立前已经产生的历史事件。"""
        return list(self._history)

    def drain_pending(self) -> list[TaskEvent]:
        """一次性取出所有待发送事件，避免 WebSocket handler 逐条阻塞。"""
        pending: list[TaskEvent] = []
        while True:
            try:
                pending.append(self._queue.get_nowait())
            except Empty:
                return pending


class InMemoryEventBus:
    """提供最小 publish/subscribe 与 task 级流式订阅能力。"""

    def __init__(self) -> None:
        self._history: dict[str, list[TaskEvent]] = defaultdict(list)
        self._callbacks: dict[str, list[Callable[[TaskEvent], None]]] = defaultdict(list)
        self._streams: dict[str, list[TaskEventStream]] = defaultdict(list)

    def subscribe(
        self,
        task_id: str,
        callback: Callable[[TaskEvent], None],
    ) -> None:
        """注册 task 级同步订阅者，供领域层和测试快速消费事件。"""
        self._callbacks[task_id].append(callback)

    def publish(self, event: TaskEvent) -> None:
        """发布事件到历史记录、同步订阅者和流式订阅者。"""
        self._history[event.task_id].append(event)
        for callback in self._callbacks[event.task_id]:
            callback(event)
        for stream in self._streams[event.task_id]:
            stream.push(event)

    def open_stream(self, task_id: str) -> TaskEventStream:
        """创建一个可被 WebSocket 消费的 task 级事件流句柄。"""
        stream = TaskEventStream(task_id=task_id, history=self._history[task_id])
        self._streams[task_id].append(stream)
        return stream

    def close_stream(self, stream: TaskEventStream) -> None:
        """在连接断开时移除订阅句柄，避免积累无效消费者。"""
        streams = self._streams.get(stream.task_id, [])
        if stream in streams:
            streams.remove(stream)
