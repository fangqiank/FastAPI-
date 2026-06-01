"""后台任务 Worker -- 使用 asyncio 处理异步长任务"""

import asyncio
import logging
import uuid
from typing import Callable, Awaitable

logger = logging.getLogger(__name__)


class BackgroundTaskQueue:
    """基于 asyncio.Queue 的后台任务队列"""

    def __init__(self) -> None:
        # 延迟创建 Queue，避免模块加载时绑定到错误的事件循环
        self._queue: asyncio.Queue[Callable[[], Awaitable[None]]] | None = None

    def _ensure_queue(self) -> asyncio.Queue[Callable[[], Awaitable[None]]]:
        if self._queue is None:
            self._queue = asyncio.Queue()
        return self._queue

    async def enqueue(self, task: Callable[[], Awaitable[None]]) -> None:
        queue = self._ensure_queue()
        await queue.put(task)
        logger.debug("任务已入队，当前队列长度: %d", queue.qsize())

    async def dequeue(self) -> Callable[[], Awaitable[None]]:
        return await self._ensure_queue().get()


async def worker_loop(queue: BackgroundTaskQueue, name: str = "worker") -> None:
    """通用 Worker 循环 -- 从队列取任务并执行"""
    logger.info("%s 已启动", name)
    while True:
        try:
            task = await queue.dequeue()
            await task()
        except asyncio.CancelledError:
            break
        except Exception as e:
            logger.error("%s 执行任务时发生错误: %s", name, e)
    logger.info("%s 已停止", name)
