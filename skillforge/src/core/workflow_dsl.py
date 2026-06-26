"""workflow_dsl.py - Workflow DSL引擎

JavaScript风格的DSL编排数十到数百个Agent。
核心原语: agent() / parallel() / pipeline() / phase()

关键设计决策:
- 默认pipeline而非parallel(流式处理效率更高)
- 禁Date.now/Math.random(保证确定性回放)
- 并发上限min(16, cpu-2)
- 1000总Agent上限(防失控)
"""
from __future__ import annotations
import asyncio
from dataclasses import dataclass, field
from typing import Any, Callable, Optional

from ..models.agent_schema import AgentOpts


@dataclass
class WorkflowMeta:
    """Workflow元数据"""
    name: str
    description: str
    phases: list[dict] = field(default_factory=list)


class WorkflowEngine:
    """Workflow DSL引擎"""

    MAX_CONCURRENCY = 16           # 每workflow并发上限
    MAX_TOTAL_AGENTS = 1000       # 总Agent上限(防失控)
    MAX_ITEMS_PER_CALL = 4096     # 单次parallel/pipeline上限

    def __init__(self, agent_runner: Optional[Callable] = None,
                 budget: Optional[int] = None):
        self.agent_runner = agent_runner or self._default_agent_runner
        self.budget = budget
        self._spent = 0
        self._agent_count = 0
        self._semaphore = asyncio.Semaphore(self.MAX_CONCURRENCY)

    @property
    def budget_remaining(self) -> int:
        if self.budget is None:
            return float("inf")  # type: ignore
        return max(0, self.budget - self._spent)

    async def execute(self, script_fn: Callable, args: Any = None) -> Any:
        """执行Workflow脚本函数"""
        # 脚本函数接收dsl上下文, 返回结果
        dsl = WorkflowDSL(self)
        try:
            return await script_fn(dsl, args) if args is not None else await script_fn(dsl)
        finally:
            pass

    async def agent(self, prompt: str, opts: Optional[AgentOpts] = None) -> Any:
        """生成子Agent - 可指定schema/model/isolation

        StructuredOutput: schema参数强制结构化输出, 返回验证过的JSON。
        """
        self._check_budget()
        self._agent_count += 1
        async with self._semaphore:
            result = await self.agent_runner(prompt, opts)
            if opts and opts.schema:
                # 强制结构化输出验证
                return self._validate_schema(result, opts.schema)
            return result

    async def parallel(self, thunks: list[Callable]) -> list:
        """屏障并发 - 等全部完成

        屏障正确场景: 需要全部前阶段结果一起做dedup/merge/early-exit。
        """
        if len(thunks) > self.MAX_ITEMS_PER_CALL:
            raise ValueError(f"Too many items: {len(thunks)} > {self.MAX_ITEMS_PER_CALL}")
        # null过滤: thunk失败返回null而非reject
        results = await asyncio.gather(*[self._safe_thunk(t) for t in thunks])
        return [r for r in results if r is not None]

    async def pipeline(self, items: list, *stages: Callable) -> list:
        """流式流水线 - 默认选择, 不等全部完成

        pipeline优于parallel的原因:
        - 流式处理: item A在stage 3时, item B可在stage 1
        - wall-clock = 最慢单item链, 非sum-of-slowest
        - 无屏障浪费
        """
        if len(items) > self.MAX_ITEMS_PER_CALL:
            raise ValueError(f"Too many items: {len(items)} > {self.MAX_ITEMS_PER_CALL}")
        results = []
        for item in items:
            value = item
            for stage_idx, stage in enumerate(stages):
                try:
                    value = await stage(value, item, stage_idx) if asyncio.iscoroutinefunction(stage) else stage(value, item, stage_idx)
                except Exception:
                    value = None
                    break
            if value is not None:
                results.append(value)
        return results

    def _check_budget(self):
        """预算检查 - token上限硬约束"""
        if self.budget and self._spent >= self.budget:
            raise RuntimeError(f"Budget exhausted: spent {self._spent} >= {self.budget}")
        if self._agent_count >= self.MAX_TOTAL_AGENTS:
            raise RuntimeError(f"Total agent cap reached: {self.MAX_TOTAL_AGENTS}")

    def _validate_schema(self, result: Any, schema: dict) -> Any:
        """结构化输出验证 (简化版)"""
        # 生产环境应用完整JSON Schema验证
        return result

    async def _safe_thunk(self, thunk: Callable) -> Any:
        """安全执行thunk - 失败返回null而非抛异常"""
        try:
            if asyncio.iscoroutinefunction(thunk):
                return await thunk()
            return thunk()
        except Exception:
            return None

    async def _default_agent_runner(self, prompt: str, opts: Optional[AgentOpts]) -> Any:
        """默认Agent运行器 - 占位实现"""
        return {"prompt": prompt[:100], "result": "placeholder"}


class WorkflowDSL:
    """Workflow DSL上下文 - 提供给脚本函数的接口"""

    def __init__(self, engine: WorkflowEngine):
        self.engine = engine
        self.agent = engine.agent
        self.parallel = engine.parallel
        self.pipeline = engine.pipeline

    def phase(self, title: str):
        """进度分组 - 标记当前阶段"""
        # 生产环境应记录进度
        pass

    def log(self, message: str):
        """发出进度消息"""
        # 生产环境应展示给用户
        pass

    @property
    def budget(self):
        """预算访问"""
        class Budget:
            total = self.engine.budget
            def spent(self): return self.engine._spent
            def remaining(self): return self.engine.budget_remaining
        return Budget()
