"""RAG 检索增强问答服务"""

import logging
import random
from datetime import datetime

from app.models.entities import Run, RunStatus, Step, StepStatus
from app.repositories.protocols import (
    VectorStoreProtocol,
    DocumentRepositoryProtocol,
    RunRepositoryProtocol,
)
from app.schemas.requests import RagQueryRequest
from app.schemas.responses import RagQueryResponse, SourceReference
from app.core.embedding import generate_mock_embedding

logger = logging.getLogger(__name__)


class RagService:
    def __init__(
        self,
        vector_store: VectorStoreProtocol,
        document_repo: DocumentRepositoryProtocol,
        run_repo: RunRepositoryProtocol,
    ):
        self._vector_store = vector_store
        self._document_repo = document_repo
        self._run_repo = run_repo

    async def query(self, request: RagQueryRequest) -> RagQueryResponse:
        logger.info("处理 RAG 查询: %s", request.query)

        top_k = request.top_k or 5

        # 创建 Run 记录执行轨迹
        run = await self._run_repo.add(Run(
            agent_name="rag-agent",
            status=RunStatus.RUNNING,
            input=request.query,
        ))

        # 模拟向量搜索
        query_embedding = generate_mock_embedding(request.query)
        search_results = await self._vector_store.search(query_embedding, top_k)

        # 记录检索步骤
        step = await self._run_repo.add_step(Step(
            run_id=run.id,
            name="vector_search",
            status=StepStatus.RUNNING,
            input=request.query,
        ))
        step.status = StepStatus.COMPLETED
        step.output = f"检索到 {len(search_results)} 个相关文档"
        await self._run_repo.update_step(step)

        # 构建来源引用
        sources = []
        for r in search_results:
            doc = await self._document_repo.get_by_id(r.document_id)
            sources.append(SourceReference(
                document_id=str(r.document_id),
                file_name=doc.file_name if doc else "",
                text=r.text,
                score=r.score,
            ))

        # 模拟 RAG 回答
        if search_results:
            answer = (
                f"基于检索到的 {len(search_results)} 个相关文档，"
                f"以下是关于「{request.query}」的回答：\n\n"
                + "\n".join(f"- {r.text}" for r in search_results[:3])
            )
        else:
            answer = f"未找到与「{request.query}」相关的文档。请先上传相关文档到知识库。"

        confidence = max((r.score for r in search_results), default=0.0)

        # 完成 Run
        run.status = RunStatus.COMPLETED
        run.output = answer
        run.completed_at = datetime.now()
        await self._run_repo.update(run)

        return RagQueryResponse(
            answer=answer,
            sources=sources,
            confidence=confidence,
            run_id=str(run.id),
        )
