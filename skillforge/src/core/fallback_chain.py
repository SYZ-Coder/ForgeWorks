"""fallback_chain.py - Fallback Model Chain

多Provider多模型有序fallback链。
错误分类决定是否fallback: 可重试vs立即失败。
"""
from __future__ import annotations
from dataclasses import dataclass
from typing import Any, Optional, Callable
from enum import Enum


class ModelErrorType(str, Enum):
    """模型错误类型"""
    AUTH = "auth"                # 401/403 - 立即失败
    RATE_LIMIT = "rate_limit"    # 429 - 立即失败
    REQUEST_SIZE = "request_size" # 请求过大 - 立即失败
    TRANSPORT = "transport"      # 网络错误 - 立即失败
    OVERLOAD = "overload"        # 529 - 可重试
    UNAVAILABLE = "unavailable"   # 503 - 可重试
    NOT_FOUND = "not_found"      # 404 - 永久切换到fallback
    INTERNAL = "internal"        # 500 - 可重试


class ModelError(Exception):
    """模型调用错误"""
    def __init__(self, error_type: ModelErrorType, message: str, code: int = 0):
        self.error_type = error_type
        self.code = code
        super().__init__(message)


@dataclass
class ModelConfig:
    """模型配置 - 跨Provider"""
    name: str                          # 模型ID (各Provider格式不同)
    provider: str = "anthropic"       # anthropic/bedrock/vertex/foundry/openai/custom
    max_tokens: int = 4096
    temperature: float = 1.0
    enable_cache: bool = True
    # Provider特定配置
    api_key: Optional[str] = None
    base_url: Optional[str] = None
    region: Optional[str] = None      # bedrock/vertex


RETRYABLE_ERRORS = {
    ModelErrorType.OVERLOAD,
    ModelErrorType.UNAVAILABLE,
    ModelErrorType.INTERNAL,
}
IMMEDIATE_FAIL_ERRORS = {
    ModelErrorType.AUTH,
    ModelErrorType.RATE_LIMIT,
    ModelErrorType.REQUEST_SIZE,
    ModelErrorType.TRANSPORT,
}


class FallbackChain:
    """多Provider多模型有序fallback链 (最多3个)"""

    def __init__(self, primary: ModelConfig,
                 fallbacks: Optional[list[ModelConfig]] = None,
                 call_fn: Optional[Callable] = None):
        self.primary = primary
        self.fallbacks = (fallbacks or [])[:3]   # 最多3个防止延迟爆炸
        self.current_model = primary               # 当前生效模型
        self._permanent_switched = False           # 模型不存在时永久切换
        self._call_fn = call_fn or self._default_call

    def call(self, prompt: str, **kwargs) -> Any:
        """调用模型 - 错误分类决定是否fallback

        重试策略:
            过载/不可用 → 重试1次在fallback
            模型不存在 → 永久切换到fallback(不再尝试原模型)
            认证/速率限制/请求过大/网络错误 → 立即失败
        """
        try:
            return self._call_fn(self.current_model, prompt, **kwargs)
        except ModelError as e:
            if e.error_type in RETRYABLE_ERRORS:
                # 可重试: 尝试fallback链
                return self._try_fallbacks(prompt, **kwargs)
            elif e.error_type == ModelErrorType.NOT_FOUND:
                # 模型不存在: 永久切换
                self._permanent_switch()
                return self._call_fn(self.current_model, prompt, **kwargs)
            else:
                # auth/rate-limit/request-size/transport: 立即失败
                raise

    def _try_fallbacks(self, prompt: str, **kwargs) -> Any:
        """尝试fallback链 - 最多1次重试per turn"""
        for fallback in self.fallbacks:
            try:
                return self._call_fn(fallback, prompt, **kwargs)
            except ModelError as e:
                if e.error_type in IMMEDIATE_FAIL_ERRORS:
                    raise  # 立即失败错误不继续fallback
                continue  # 重试型错误, 继续下一个fallback
        # 所有fallback都失败
        raise ModelError(ModelErrorType.UNAVAILABLE, "All fallback models failed")

    def _permanent_switch(self):
        """模型不存在时永久切换到第一个fallback"""
        if self.fallbacks and not self._permanent_switched:
            self.current_model = self.fallbacks[0]
            self._permanent_switched = True

    def _default_call(self, model: ModelConfig, prompt: str, **kwargs) -> Any:
        """默认调用实现 - 生产环境应替换为真实Provider SDK调用"""
        # 占位实现: 返回模拟响应
        return {
            "model": model.name,
            "content": f"[{model.provider}/{model.name}] Response to: {prompt[:100]}",
            "tool_calls": [],
            "usage": {"input_tokens": 100, "output_tokens": 50},
        }

    @classmethod
    def classify_error(cls, status_code: int, message: str = "") -> ModelErrorType:
        """根据HTTP状态码分类错误"""
        if status_code in (401, 403):
            return ModelErrorType.AUTH
        elif status_code == 429:
            return ModelErrorType.RATE_LIMIT
        elif status_code == 404:
            return ModelErrorType.NOT_FOUND
        elif status_code == 413:
            return ModelErrorType.REQUEST_SIZE
        elif status_code == 429:
            return ModelErrorType.RATE_LIMIT
        elif status_code == 500:
            return ModelErrorType.INTERNAL
        elif status_code == 503:
            return ModelErrorType.UNAVAILABLE
        elif status_code == 529:
            return ModelErrorType.OVERLOAD
        return ModelErrorType.INTERNAL
