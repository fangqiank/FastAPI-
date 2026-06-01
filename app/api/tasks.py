"""POST /tasks + GET /tasks/{task_id} -- 异步任务管理"""

import uuid

from fastapi import APIRouter, Depends

from app.core.exceptions import ValidationException, NotFoundException
from app.schemas.requests import CreateTaskRequest
from app.schemas.responses import TaskResponse
from app.services.task_service import TaskService
from app.workers.background import BackgroundTaskQueue
from app.core.deps import get_task_service, get_task_queue

router = APIRouter()


@router.post("", response_model=TaskResponse, summary="创建异步任务", status_code=202)
async def create_task(
    request: CreateTaskRequest,
    task_service: TaskService = Depends(get_task_service),
    task_queue: BackgroundTaskQueue = Depends(get_task_queue),
):
    """创建异步长任务，返回 task_id"""
    task = await task_service.create(request.type, request.input)

    task_id = task.id

    async def execute():
        await task_service.execute_mock_task(task_id, request.type)

    await task_queue.enqueue(execute)

    return TaskResponse(
        task_id=str(task.id),
        type=task.type,
        status=task.status.value,
        progress=task.progress,
        created_at=task.created_at,
    )


@router.get("/{task_id}", response_model=TaskResponse, summary="查询任务状态")
async def get_task_status(
    task_id: str,
    task_service: TaskService = Depends(get_task_service),
):
    """查询任务状态与结果"""
    try:
        tid = uuid.UUID(task_id)
    except ValueError:
        raise ValidationException("无效的 task_id 格式")

    task = await task_service.get_status(tid)
    if not task:
        raise NotFoundException("任务", task_id)

    return TaskResponse(
        task_id=str(task.id),
        type=task.type,
        status=task.status.value,
        progress=task.progress,
        result=task.result,
        error=task.error,
        created_at=task.created_at,
        completed_at=task.completed_at,
    )
