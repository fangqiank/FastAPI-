import logging

from fastapi import HTTPException, Request
from fastapi.responses import JSONResponse

logger = logging.getLogger(__name__)


class FastApiException(HTTPException):
    """项目基础异常"""

    def __init__(self, status_code: int, detail: str):
        super().__init__(status_code=status_code, detail=detail)


class NotFoundException(FastApiException):
    """资源未找到"""

    def __init__(self, resource: str, key: str):
        super().__init__(status_code=404, detail=f"资源 {resource} 未找到（Key: {key}）")


class ValidationException(FastApiException):
    """校验失败"""

    def __init__(self, detail: str):
        super().__init__(status_code=400, detail=detail)


async def global_exception_handler(request: Request, exc: Exception) -> JSONResponse:
    """兜底异常处理器 -- 避免未预期异常泄露内部信息"""
    logger.exception("未处理异常: %s %s -> %s", request.method, request.url.path, exc)
    return JSONResponse(status_code=500, content={"detail": "内部服务器错误"})
