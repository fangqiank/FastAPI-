"""GET /runs/{run_id}/trace -- 查询执行轨迹"""

import uuid

from fastapi import APIRouter, Depends

from app.core.exceptions import ValidationException, NotFoundException
from app.schemas.responses import RunTraceResponse, RunDetail, StepDetail, ToolCallDetail
from app.services.run_service import RunService
from app.core.deps import get_run_service

router = APIRouter()


@router.get("/{run_id}/trace", response_model=RunTraceResponse, summary="查询执行轨迹")
async def get_run_trace(
    run_id: str,
    run_service: RunService = Depends(get_run_service),
):
    """查看 Run / Step / Tool 调用的完整层级"""
    try:
        rid = uuid.UUID(run_id)
    except ValueError:
        raise ValidationException("无效的 run_id 格式")

    run = await run_service.get_trace(rid)
    if not run:
        raise NotFoundException("Run", run_id)

    return RunTraceResponse(
        run=RunDetail(
            id=str(run.id),
            agent_name=run.agent_name,
            status=run.status.value,
            input=run.input,
            output=run.output,
            started_at=run.started_at,
            completed_at=run.completed_at,
        ),
        steps=[
            StepDetail(
                id=str(s.id),
                name=s.name,
                status=s.status.value,
                input=s.input,
                output=s.output,
                started_at=s.started_at,
                completed_at=s.completed_at,
                tool_calls=[
                    ToolCallDetail(
                        id=str(tc.id),
                        tool_name=tc.tool_name,
                        arguments=tc.arguments,
                        result=tc.result,
                        started_at=tc.started_at,
                        completed_at=tc.completed_at,
                    )
                    for tc in s.tool_calls
                ],
            )
            for s in run.steps
        ],
    )
