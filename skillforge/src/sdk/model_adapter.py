"""model_adapter.py - 多Provider适配器

Anthropic/Bedrock/Vertex/Foundry/OpenAI/Custom统一抽象。
"""
from __future__ import annotations
from typing import Optional, TYPE_CHECKING

from ..core.fallback_chain import FallbackChain, ModelConfig

if TYPE_CHECKING:
    from .session import Session


class ModelAdapter:
    """多Provider适配 - 跨供应商统一接口"""

    def __init__(self, fallback_chain: FallbackChain):
        self.fallback_chain = fallback_chain

    def call(self, session: "Session", prompt: str, context: dict) -> dict:
        """调用LLM - 支持streaming、prompt caching

        返回:
            {
                "content": str,
                "tool_calls": [{"id":..., "name":..., "input":...}, ...],
                "usage": {"input_tokens":..., "output_tokens":...}
            }
        """
        # 注入系统提示和工具定义
        system_prompt = session.get_system_prompt()
        full_prompt = f"{system_prompt}\n\nUser: {prompt}" if system_prompt else prompt

        # 使用fallback chain调用 (自带错误分类和重试)
        result = self.fallback_chain.call(full_prompt, context=context)

        # 适配响应格式
        if isinstance(result, dict):
            return {
                "content": result.get("content", ""),
                "tool_calls": result.get("tool_calls", []),
                "usage": result.get("usage", {}),
            }
        return {"content": str(result), "tool_calls": [], "usage": {}}


# ========== Provider工厂 ==========
def create_anthropic_adapter(model: str = "sonnet", api_key: Optional[str] = None) -> ModelAdapter:
    """创建Anthropic适配器"""
    primary = ModelConfig(
        name=model, provider="anthropic",
        api_key=api_key, enable_cache=True,
    )
    chain = FallbackChain(primary=primary)
    return ModelAdapter(chain)


def create_multi_provider_adapter(
    primary: ModelConfig,
    fallbacks: Optional[list[ModelConfig]] = None,
) -> ModelAdapter:
    """创建多Provider适配器 - 跨供应商fallback"""
    chain = FallbackChain(primary=primary, fallbacks=fallbacks)
    return ModelAdapter(chain)
