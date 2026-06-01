"""任务仓库 -- InMemory 实现"""

import uuid
from typing import Optional

from app.models.entities import TaskItem


class InMemoryTaskRepository:
    def __init__(self) -> None:
        self._store: dict[uuid.UUID, TaskItem] = {}

    async def get_by_id(self, task_id: uuid.UUID) -> Optional[TaskItem]:
        return self._store.get(task_id)

    async def add(self, task: TaskItem) -> TaskItem:
        self._store[task.id] = task
        return task

    async def update(self, task: TaskItem) -> None:
        self._store[task.id] = task

    async def is_healthy(self) -> bool:
        return True
