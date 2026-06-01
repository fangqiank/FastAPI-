"""FastAPI 后端入口 -- DI 编排 + 中间件 + 路由注册"""

import asyncio
import logging
from contextlib import asynccontextmanager

from fastapi import FastAPI

from app.core.config import settings
from app.core.deps import get_task_queue
from app.core.middleware import RequestLoggingMiddleware
from app.core.exceptions import global_exception_handler
from app.api import health, rag, documents, tasks, runs
from app.workers.background import worker_loop

# 配置日志
logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s %(levelname)s %(name)s: %(message)s",
)
logger = logging.getLogger(__name__)

# ---- 后台 Worker 生命周期管理 ----
_worker_tasks: list[asyncio.Task] = []


@asynccontextmanager
async def lifespan(app: FastAPI):
    """启动时创建 Worker，关闭时取消"""
    queue = get_task_queue()
    loop = asyncio.get_event_loop()
    for i in range(settings.worker_count):
        t = loop.create_task(worker_loop(queue, f"worker-{i}"))
        _worker_tasks.append(t)
    logger.info("后台 Worker 已启动")
    yield
    for t in _worker_tasks:
        t.cancel()
    logger.info("后台 Worker 已停止")


# ---- 创建 FastAPI 应用 ----
app = FastAPI(
    title=f"{settings.app_name} 后端接口文档",
    version=settings.version,
    description="AI Agent / RAG 场景的 FastAPI 分层架构后端",
    lifespan=lifespan,
)

# 中间件
app.add_middleware(RequestLoggingMiddleware)

# 全局异常处理
app.add_exception_handler(Exception, global_exception_handler)

# 注册路由
app.include_router(health.router, prefix="/health", tags=["健康检查"])
app.include_router(rag.router, prefix="/rag", tags=["RAG 问答"])
app.include_router(documents.router, prefix="/documents", tags=["文档管理"])
app.include_router(tasks.router, prefix="/tasks", tags=["异步任务"])
app.include_router(runs.router, prefix="/runs", tags=["执行轨迹"])
