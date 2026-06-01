"""GET /health -- 健康检查"""

import time
from datetime import datetime

from fastapi import APIRouter, Depends

from app.schemas.responses import HealthResponse, ComponentHealth
from app.repositories.protocols import (
    DocumentRepositoryProtocol,
    TaskRepositoryProtocol,
    RunRepositoryProtocol,
    VectorStoreProtocol,
)
from app.core.deps import get_document_repo, get_task_repo, get_run_repo, get_vector_store

router = APIRouter()


@router.get("", response_model=HealthResponse, summary="健康检查")
async def health_check(
    document_repo: DocumentRepositoryProtocol = Depends(get_document_repo),
    task_repo: TaskRepositoryProtocol = Depends(get_task_repo),
    run_repo: RunRepositoryProtocol = Depends(get_run_repo),
    vector_store: VectorStoreProtocol = Depends(get_vector_store),
):
    """检查服务、存储、向量库状态"""
    services = {}
    overall_healthy = True

    checks = [
        ("document_store", document_repo.is_healthy, "文档仓库"),
        ("task_store", task_repo.is_healthy, "任务仓库"),
        ("run_store", run_repo.is_healthy, "执行轨迹仓库"),
        ("vector_db", vector_store.is_healthy, "向量数据库"),
    ]

    for name, check_fn, description in checks:
        start = time.time()
        try:
            healthy = await check_fn()
            status = "healthy" if healthy else "unhealthy"
            if not healthy:
                overall_healthy = False
        except Exception:
            status = "unhealthy"
            overall_healthy = False
        elapsed = (time.time() - start) * 1000
        services[name] = ComponentHealth(
            status=status,
            description=description,
            response_time_ms=elapsed,
        )

    return HealthResponse(
        status="healthy" if overall_healthy else "degraded",
        timestamp=datetime.now(),
        services=services,
    )
