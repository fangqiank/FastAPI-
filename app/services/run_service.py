"""Run 执行轨迹服务 -- 记录 Agent 运行的完整步骤和工具调用"""

import logging
import uuid
from datetime import datetime

from app.models.entities import Run, RunStatus, Step, StepStatus, ToolCall
from app.repositories.protocols import RunRepositoryProtocol

logger = logging.getLogger(__name__)


class RunService:
    def __init__(self, run_repo: RunRepositoryProtocol):
        self._run_repo = run_repo

    async def create(self, agent_name: str, run_input: str) -> Run:
        run = Run(agent_name=agent_name, status=RunStatus.RUNNING, input=run_input)
        await self._run_repo.add(run)
        logger.info("创建 Run: %s (Agent: %s)", run.id, agent_name)
        return run

    async def get_trace(self, run_id: uuid.UUID) -> Run | None:
        return await self._run_repo.get_trace(run_id)

    async def add_step(self, run_id: uuid.UUID, name: str, step_input: str) -> Step:
        step = Step(run_id=run_id, name=name, status=StepStatus.RUNNING, input=step_input)
        await self._run_repo.add_step(step)
        logger.info("Run %s 添加步骤: %s", run_id, name)
        return step

    async def complete_step(self, step_id: uuid.UUID, output: str) -> None:
        step = await self._run_repo.get_step_by_id(step_id)
        if not step:
            logger.warning("Step %s 不存在，无法完成", step_id)
            return
        step.status = StepStatus.COMPLETED
        step.output = output
        step.completed_at = datetime.now()
        await self._run_repo.update_step(step)
        logger.info("Step %s 完成", step_id)

    async def add_tool_call(self, step_id: uuid.UUID, tool_name: str, arguments: str) -> ToolCall:
        tc = ToolCall(step_id=step_id, tool_name=tool_name, arguments=arguments)
        await self._run_repo.add_tool_call(tc)
        logger.info("步骤 %s 添加工具调用: %s", step_id, tool_name)
        return tc

    async def complete_run(self, run_id: uuid.UUID, output: str) -> None:
        run = await self._run_repo.get_by_id(run_id)
        if not run:
            return
        run.status = RunStatus.COMPLETED
        run.output = output
        run.completed_at = datetime.now()
        await self._run_repo.update(run)
        logger.info("Run 完成: %s", run_id)
