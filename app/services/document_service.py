"""文档处理服务"""

import logging
import uuid
from datetime import datetime

from app.models.entities import Document, DocumentStatus, TaskItem, TaskStatus
from app.repositories.protocols import (
    DocumentRepositoryProtocol,
    TaskRepositoryProtocol,
    VectorStoreProtocol,
)
from app.schemas.responses import DocumentUploadResponse
from app.core.embedding import generate_mock_embedding

logger = logging.getLogger(__name__)


class DocumentService:
    def __init__(
        self,
        document_repo: DocumentRepositoryProtocol,
        task_repo: TaskRepositoryProtocol,
        vector_store: VectorStoreProtocol,
    ):
        self._document_repo = document_repo
        self._task_repo = task_repo
        self._vector_store = vector_store

    async def upload(
        self, file_name: str, content_type: str, content: str
    ) -> DocumentUploadResponse:
        logger.info("上传文档: %s", file_name)

        # 创建文档实体
        document = Document(
            file_name=file_name,
            content_type=content_type,
            content=content,
            status=DocumentStatus.PENDING,
        )
        await self._document_repo.add(document)

        # 创建异步处理任务
        task = TaskItem(
            type="document_process",
            status=TaskStatus.PENDING,
            input=str(document.id),
        )
        await self._task_repo.add(task)

        logger.info("文档 %s 已创建，处理任务 %s", document.id, task.id)

        return DocumentUploadResponse(
            document_id=str(document.id),
            task_id=str(task.id),
            status="processing",
            message=f"文档 '{file_name}' 已上传，正在后台处理中",
        )

    async def process_document(self, document_id: str) -> None:
        """处理文档 -- 分块并存入向量库"""
        doc = await self._document_repo.get_by_id(uuid.UUID(document_id))
        if not doc:
            logger.warning("文档 %s 不存在，跳过处理", document_id)
            return

        logger.info("开始处理文档: %s (%s)", document_id, doc.file_name)

        doc.status = DocumentStatus.PROCESSING
        await self._document_repo.update(doc)

        # 分块
        chunks = [c for c in doc.content.split("\n\n") if c.strip()]
        doc.chunk_count = len(chunks)

        # 将分块存入向量库
        doc_uuid = uuid.UUID(document_id)
        for chunk in chunks:
            embedding = generate_mock_embedding(chunk)
            await self._vector_store.store(doc_uuid, chunk, embedding)

        doc.status = DocumentStatus.COMPLETED
        await self._document_repo.update(doc)

        logger.info("文档 %s 处理完成，共 %d 个分块已入向量库", document_id, len(chunks))
