"""event_bus.py - 事件总线

会话级事件发布/订阅, 用于跨组件解耦通信。
"""
from __future__ import annotations
from collections import defaultdict
from typing import Any, Callable


class EventBus:
    """事件总线 - 发布/订阅模式"""

    def __init__(self):
        self._subscribers: dict[str, list[Callable]] = defaultdict(list)

    def subscribe(self, event: str, handler: Callable):
        """订阅事件"""
        self._subscribers[event].append(handler)

    def unsubscribe(self, event: str, handler: Callable):
        """取消订阅"""
        if handler in self._subscribers[event]:
            self._subscribers[event].remove(handler)

    def publish(self, event: str, data: Any = None):
        """发布事件 - 同步通知所有订阅者"""
        for handler in self._subscribers[event]:
            try:
                handler(data)
            except Exception:
                continue  # 单个handler失败不影响其他

    async def publish_async(self, event: str, data: Any = None):
        """异步发布事件"""
        import asyncio
        tasks = []
        for handler in self._subscribers[event]:
            if asyncio.iscoroutinefunction(handler):
                tasks.append(handler(data))
            else:
                handler(data)
        if tasks:
            await asyncio.gather(*tasks, return_exceptions=True)


# 全局事件总线实例
_global_bus = EventBus()


def get_event_bus() -> EventBus:
    """获取全局事件总线"""
    return _global_bus
