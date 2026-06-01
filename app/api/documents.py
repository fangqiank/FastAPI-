"""POST /documents/upload -- 文档上传"""

import uuid

from fastapi import APIRouter, UploadFile, File, Depends

from app.core.config import settings
from app.core.exceptions import ValidationException
from app.schemas.responses import DocumentUploadResponse
from app.services.document_service import DocumentService
from app.services.task_service import TaskService
from app.workers.background import BackgroundTaskQueue
from app.core.deps import get_document_service, get_task_service, get_task_queue

router = APIRouter()


@router.post(
    "/upload",
    response_model=DocumentUploadResponse,
    summary="文档上传",
    status_code=202,
)
async def upload_document(
    file: UploadFile = File(..., description="要上传的文件"),
    document_service: DocumentService = Depends(get_document_service),
    task_service: TaskService = Depends(get_task_service),
    task_queue: BackgroundTaskQueue = Depends(get_task_queue),
):
    """上传文档到知识库，后台异步处理"""
    content_bytes = await file.read(settings.max_upload_size_bytes + 1)
    if len(content_bytes) > settings.max_upload_size_bytes:
        raise ValidationException(
            f"文件大小超过限制（最大 {settings.max_upload_size_bytes // 1024 // 1024}MB）"
        )
    content = content_bytes.decode("utf-8", errors="replace")

    result = await document_service.upload(
        file_name=file.filename or "unknown",
        content_type=file.content_type or "application/octet-stream",
        content=content,
    )

    # 将处理任务入队
    document_id = result.document_id
    task_id = result.task_id

    async def process():
        try:
            await document_service.process_document(document_id)
            await task_service.complete(
                uuid.UUID(task_id),
                f"文档处理完成，ID: {document_id}",
            )
        except Exception as e:
            await task_service.fail(
                uuid.UUID(task_id),
                str(e),
            )

    await task_queue.enqueue(process)

    return result
