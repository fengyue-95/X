"""任务实时流 WebSocket 接口。"""

from __future__ import annotations

import asyncio

from fastapi import APIRouter, WebSocket, WebSocketDisconnect

from control_tower_api.realtime.event_bus import InMemoryEventBus

router = APIRouter(tags=["realtime"])


def get_event_bus(websocket: WebSocket) -> InMemoryEventBus:
    """从应用状态中取得事件总线，避免实时层直接依赖全局变量。"""
    return websocket.app.state.event_bus


@router.websocket("/ws/tasks")
async def task_event_stream(websocket: WebSocket) -> None:
    """按 task 维度输出实时事件流。

    当前实现采用轻量轮询：
    - 先回放历史事件，保证重连后能补齐上下文
    - 再持续轮询队列和断连状态，避免把复杂消息中间件提前做重
    """

    task_id = websocket.query_params.get("task_id")
    if not task_id:
        await websocket.close(code=1008)
        return

    await websocket.accept()
    event_bus = get_event_bus(websocket)
    stream = event_bus.open_stream(task_id)
    try:
        for event in stream.replay_history():
            await websocket.send_json(event.model_dump(mode="json"))

        while True:
            try:
                message = await asyncio.wait_for(websocket.receive(), timeout=0.05)
            except TimeoutError:
                message = None

            if message and message["type"] == "websocket.disconnect":
                break

            for event in stream.drain_pending():
                await websocket.send_json(event.model_dump(mode="json"))
    except WebSocketDisconnect:
        return
    finally:
        event_bus.close_stream(stream)
