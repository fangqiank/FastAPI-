"""请求模型 -- Pydantic 自动校验"""

from pydantic import BaseModel, Field


class RagQueryRequest(BaseModel):
    """RAG 查询请求"""

    query: str = Field(..., min_length=1, max_length=2000, description="查询内容")
    top_k: int | None = Field(None, ge=1, le=50, description="返回结果数量")
    collection: str | None = Field(None, max_length=100, description="知识库集合名称")


class CreateTaskRequest(BaseModel):
    """创建异步任务请求"""

    type: str = Field(..., description="任务类型")
    input: str = Field(..., min_length=1, max_length=10000, description="任务输入参数（JSON）")
