"""test_fallback_chain.py - Fallback Model Chain测试"""
import sys
import pytest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent.parent.parent))

from src.core.fallback_chain import (
    FallbackChain, ModelConfig, ModelError, ModelErrorType,
)


class TestFallbackChain:
    def test_primary_success(self):
        def call_fn(model, prompt, **kw):
            return {"model": model.name, "content": "ok"}
        chain = FallbackChain(
            primary=ModelConfig(name="opus"),
            call_fn=call_fn,
        )
        result = chain.call("test")
        assert result["model"] == "opus"

    def test_retryable_error_triggers_fallback(self):
        call_count = [0]
        def call_fn(model, prompt, **kw):
            call_count[0] += 1
            if model.name == "opus":
                raise ModelError(ModelErrorType.OVERLOAD, "overloaded")
            return {"model": model.name, "content": "fallback ok"}
        chain = FallbackChain(
            primary=ModelConfig(name="opus"),
            fallbacks=[ModelConfig(name="sonnet")],
            call_fn=call_fn,
        )
        result = chain.call("test")
        assert result["model"] == "sonnet"

    def test_auth_error_raises_immediately(self):
        def call_fn(model, prompt, **kw):
            raise ModelError(ModelErrorType.AUTH, "invalid key")
        chain = FallbackChain(
            primary=ModelConfig(name="opus"),
            fallbacks=[ModelConfig(name="sonnet")],
            call_fn=call_fn,
        )
        with pytest.raises(ModelError):
            chain.call("test")

    def test_not_found_permanent_switch(self):
        switch_count = [0]
        def call_fn(model, prompt, **kw):
            if model.name == "opus" and switch_count[0] == 0:
                switch_count[0] += 1
                raise ModelError(ModelErrorType.NOT_FOUND, "not found")
            return {"model": model.name}
        chain = FallbackChain(
            primary=ModelConfig(name="opus"),
            fallbacks=[ModelConfig(name="sonnet")],
            call_fn=call_fn,
        )
        # 第一次: opus not found → 永久切换到sonnet
        result1 = chain.call("test")
        assert result1["model"] == "sonnet"
        assert chain._permanent_switched is True
        # 第二次: 直接用sonnet
        result2 = chain.call("test")
        assert result2["model"] == "sonnet"

    def test_error_classification(self):
        assert FallbackChain.classify_error(401) == ModelErrorType.AUTH
        assert FallbackChain.classify_error(429) == ModelErrorType.RATE_LIMIT
        assert FallbackChain.classify_error(404) == ModelErrorType.NOT_FOUND
        assert FallbackChain.classify_error(529) == ModelErrorType.OVERLOAD
