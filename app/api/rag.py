"""POST /rag/query -- RAG 检索增强问答"""

from fastapi import APIRouter, Depends

from app.schemas.requests import RagQueryRequest
from app.schemas.responses import RagQueryResponse
from app.services.rag_service import RagService
from app.core.deps import get_rag_service

router = APIRouter()


@router.post("/query", response_model=RagQueryResponse, summary="RAG 检索增强问答")
async def rag_query(
    request: RagQueryRequest,
    rag_service: RagService = Depends(get_rag_service),
):
    """检索增强问答入口"""
    return await rag_service.query(request)
