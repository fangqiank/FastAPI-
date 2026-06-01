"""响应模型"""

from __future__ import annotations

from datetime import datetime
from typing import Any, Optional

from pydantic import BaseModel


# --- 健康检查 ---

class ComponentHealth(BaseModel):
    status: str
    description: str | None = None
    response_time_ms: float = 0.0


class HealthResponse(BaseModel):
    status: str
    timestamp: datetime
    services: dict[str, ComponentHealth]


# --- RAG ---

class SourceReference(BaseModel):
    document_id: str
    file_name: str = ""
    text: str = ""
    score: float = 0.0


class RagQueryResponse(BaseModel):
    answer: str
    sources: list[SourceReference] = []
    confidence: float = 0.0
    run_id: str


# --- 文档上传 ---

class DocumentUploadResponse(BaseModel):
    document_id: str
    task_id: str
    status: str = "processing"
    message: str


# --- 任务 ---

class TaskResponse(BaseModel):
    task_id: str
    type: str
    status: str
    progress: float = 0.0
    result: Optional[str] = None
    error: Optional[str] = None
    created_at: datetime
    completed_at: Optional[datetime] = None


# --- Run 轨迹 ---

class ToolCallDetail(BaseModel):
    id: str
    tool_name: str
    arguments: str
    result: Optional[str] = None
    started_at: datetime
    completed_at: Optional[datetime] = None


class StepDetail(BaseModel):
    id: str
    name: str
    status: str
    input: str
    output: Optional[str] = None
    started_at: datetime
    completed_at: Optional[datetime] = None
    tool_calls: list[ToolCallDetail] = []


class RunDetail(BaseModel):
    id: str
    agent_name: str
    status: str
    input: str
    output: Optional[str] = None
    started_at: datetime
    completed_at: Optional[datetime] = None


class RunTraceResponse(BaseModel):
    run: RunDetail
    steps: list[StepDetail] = []
