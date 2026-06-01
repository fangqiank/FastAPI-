"""Run 仓库 -- InMemory 实现，支持 Run -> Steps -> ToolCalls 层级"""

import copy
import uuid
from typing import Optional

from app.models.entities import Run, Step, ToolCall


class InMemoryRunRepository:
    def __init__(self) -> None:
        self._runs: dict[uuid.UUID, Run] = {}
        self._steps: dict[uuid.UUID, Step] = {}
        self._tool_calls: dict[uuid.UUID, ToolCall] = {}

    async def get_by_id(self, run_id: uuid.UUID) -> Optional[Run]:
        return self._runs.get(run_id)

    async def add(self, run: Run) -> Run:
        self._runs[run.id] = run
        return run

    async def update(self, run: Run) -> None:
        self._runs[run.id] = run

    async def add_step(self, step: Step) -> Step:
        self._steps[step.id] = step
        if run := self._runs.get(step.run_id):
            run.steps.append(step)
        return step

    async def get_step_by_id(self, step_id: uuid.UUID) -> Optional[Step]:
        return self._steps.get(step_id)

    async def update_step(self, step: Step) -> None:
        self._steps[step.id] = step
        # 同步 Run 中的引用
        if run := self._runs.get(step.run_id):
            for i, s in enumerate(run.steps):
                if s.id == step.id:
                    run.steps[i] = step
                    break

    async def add_tool_call(self, tool_call: ToolCall) -> ToolCall:
        self._tool_calls[tool_call.id] = tool_call
        if step := self._steps.get(tool_call.step_id):
            step.tool_calls.append(tool_call)
        return tool_call

    async def get_trace(self, run_id: uuid.UUID) -> Optional[Run]:
        """获取完整的 Run 轨迹（含 Steps + ToolCalls）"""
        run = self._runs.get(run_id)
        if not run:
            return None

        # 深拷贝避免污染原对象
        run = copy.deepcopy(run)
        run.steps = [copy.deepcopy(s) for s in self._steps.values() if s.run_id == run_id]
        for step in run.steps:
            step.tool_calls = [copy.deepcopy(tc) for tc in self._tool_calls.values() if tc.step_id == step.id]
        return run

    async def is_healthy(self) -> bool:
        return True
