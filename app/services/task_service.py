"""任务管理服务"""

import asyncio
import logging
import uuid
from datetime import datetime

from app.models.entities import TaskItem, TaskStatus
from app.repositories.protocols import TaskRepositoryProtocol

logger = logging.getLogger(__name__)


class TaskService:
    def __init__(self, task_repo: TaskRepositoryProtocol):
        self._task_repo = task_repo

    async def create(self, task_type: str, task_input: str) -> TaskItem:
        task = TaskItem(type=task_type, status=TaskStatus.PENDING, input=task_input)
        await self._task_repo.add(task)
        logger.info("创建任务: %s (类型: %s)", task.id, task_type)
        return task

    async def get_status(self, task_id: uuid.UUID) -> TaskItem | None:
        return await self._task_repo.get_by_id(task_id)

    async def update_progress(self, task_id: uuid.UUID, progress: float) -> None:
        task = await self._task_repo.get_by_id(task_id)
        if not task:
            return
        task.progress = max(0.0, min(100.0, progress))
        await self._task_repo.update(task)

    async def complete(self, task_id: uuid.UUID, result: str) -> None:
        task = await self._task_repo.get_by_id(task_id)
        if not task:
            return
        task.status = TaskStatus.COMPLETED
        task.result = result
        task.progress = 100.0
        task.completed_at = datetime.now()
        await self._task_repo.update(task)
        logger.info("任务完成: %s", task_id)

    async def fail(self, task_id: uuid.UUID, error: str) -> None:
        task = await self._task_repo.get_by_id(task_id)
        if not task:
            return
        task.status = TaskStatus.FAILED
        task.error = error
        task.completed_at = datetime.now()
        await self._task_repo.update(task)
        logger.error("任务失败: %s - %s", task_id, error)

    async def execute_mock_task(self, task_id: uuid.UUID, task_type: str) -> None:
        """执行 mock 任务，模拟进度推进"""
        try:
            await self.update_progress(task_id, 25)
            await asyncio.sleep(1)

            await self.update_progress(task_id, 50)
            await asyncio.sleep(1)

            await self.update_progress(task_id, 75)
            await asyncio.sleep(0.5)

            await self.complete(task_id, f"任务 '{task_type}' 执行完成")
        except Exception as e:
            await self.fail(task_id, str(e))
