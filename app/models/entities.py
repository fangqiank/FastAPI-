"""领域实体 -- 纯数据模型，不依赖框架"""

from __future__ import annotations

import uuid
from datetime import datetime
from enum import Enum
from typing import Optional


class TaskStatus(str, Enum):
    PENDING = "pending"
    RUNNING = "running"
    COMPLETED = "completed"
    FAILED = "failed"


class RunStatus(str, Enum):
    PENDING = "pending"
    RUNNING = "running"
    COMPLETED = "completed"
    FAILED = "failed"


class StepStatus(str, Enum):
    PENDING = "pending"
    RUNNING = "running"
    COMPLETED = "completed"
    FAILED = "failed"


class DocumentStatus(str, Enum):
    PENDING = "pending"
    PROCESSING = "processing"
    COMPLETED = "completed"
    FAILED = "failed"


class Document:
    """文档实体 -- 知识库文档"""

    def __init__(
        self,
        id: uuid.UUID | None = None,
        file_name: str = "",
        content_type: str = "",
        content: str = "",
        chunk_count: int = 0,
        status: DocumentStatus = DocumentStatus.PENDING,
    ):
        self.id = id or uuid.uuid4()
        self.file_name = file_name
        self.content_type = content_type
        self.content = content
        self.chunk_count = chunk_count
        self.status = status
        self.created_at = datetime.now()


class TaskItem:
    """异步任务实体 -- 长时间运行的后台任务"""

    def __init__(
        self,
        id: uuid.UUID | None = None,
        type: str = "",
        status: TaskStatus = TaskStatus.PENDING,
        input: str = "",
    ):
        self.id = id or uuid.uuid4()
        self.type = type
        self.status = status
        self.input = input
        self.result: Optional[str] = None
        self.error: Optional[str] = None
        self.progress: float = 0.0
        self.created_at = datetime.now()
        self.completed_at: Optional[datetime] = None


class Run:
    """Agent 执行 Run -- 一次完整的 Agent 运行"""

    def __init__(
        self,
        id: uuid.UUID | None = None,
        agent_name: str = "",
        status: RunStatus = RunStatus.PENDING,
        input: str = "",
    ):
        self.id = id or uuid.uuid4()
        self.agent_name = agent_name
        self.status = status
        self.input = input
        self.output: Optional[str] = None
        self.steps: list[Step] = []
        self.started_at = datetime.now()
        self.completed_at: Optional[datetime] = None


class Step:
    """Run 中的执行步骤"""

    def __init__(
        self,
        run_id: uuid.UUID,
        id: uuid.UUID | None = None,
        name: str = "",
        status: StepStatus = StepStatus.PENDING,
        input: str = "",
    ):
        self.id = id or uuid.uuid4()
        self.run_id = run_id
        self.name = name
        self.status = status
        self.input = input
        self.output: Optional[str] = None
        self.tool_calls: list[ToolCall] = []
        self.started_at = datetime.now()
        self.completed_at: Optional[datetime] = None


class ToolCall:
    """Step 中的工具调用记录"""

    def __init__(
        self,
        step_id: uuid.UUID,
        id: uuid.UUID | None = None,
        tool_name: str = "",
        arguments: str = "",
    ):
        self.id = id or uuid.uuid4()
        self.step_id = step_id
        self.tool_name = tool_name
        self.arguments = arguments
        self.result: Optional[str] = None
        self.started_at = datetime.now()
        self.completed_at: Optional[datetime] = None
