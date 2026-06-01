"""DI 依赖注入 -- FastAPI Depends() 使用这些函数"""

from app.repositories.document_repo import InMemoryDocumentRepository
from app.repositories.run_repo import InMemoryRunRepository
from app.repositories.task_repo import InMemoryTaskRepository
from app.repositories.vector_store import InMemoryVectorStore
from app.repositories.protocols import (
    DocumentRepositoryProtocol,
    TaskRepositoryProtocol,
    RunRepositoryProtocol,
    VectorStoreProtocol,
)
from app.services.document_service import DocumentService
from app.services.rag_service import RagService
from app.services.run_service import RunService
from app.services.task_service import TaskService
from app.workers.background import BackgroundTaskQueue

# ---- 全局单例（InMemory 实现） ----
_document_repo = InMemoryDocumentRepository()
_task_repo = InMemoryTaskRepository()
_run_repo = InMemoryRunRepository()
_vector_store = InMemoryVectorStore()
_task_queue = BackgroundTaskQueue()

_rag_service = RagService(_vector_store, _document_repo, _run_repo)
_document_service = DocumentService(_document_repo, _task_repo, _vector_store)
_task_service = TaskService(_task_repo)
_run_service = RunService(_run_repo)


def get_rag_service() -> RagService:
    return _rag_service


def get_document_service() -> DocumentService:
    return _document_service


def get_task_service() -> TaskService:
    return _task_service


def get_run_service() -> RunService:
    return _run_service


def get_task_queue() -> BackgroundTaskQueue:
    return _task_queue


def get_document_repo() -> DocumentRepositoryProtocol:
    return _document_repo


def get_task_repo() -> TaskRepositoryProtocol:
    return _task_repo


def get_run_repo() -> RunRepositoryProtocol:
    return _run_repo


def get_vector_store() -> VectorStoreProtocol:
    return _vector_store
