"""run.py - LoopEngine 研发闭环提效流水线入口

用法:
    # dry_run (默认, 无需 API key, 演示完整 6 阶段并打印 summary)
    python run.py [scope]

    # 真实运行 (需配置 agent_models + API key, 见 config/qa-loop.yaml)
    python run.py src/payment/ --no-dry-run

    # 断点续跑 (从最近 checkpoint 继续)
    python run.py src/payment/ --resume

环境变量 (真实运行时):
    RELAY_API_KEY=xxx        # 中转代理 key
    # 或各 agent 在 yaml 里直接写 api_key

可配置项 (命令行覆盖 yaml):
    --config PATH            # 配置文件
    --checkpoint-dir PATH    # checkpoint 落盘目录 (默认 ./.qa-checkpoints)
    --max-iterations N       # 覆盖 loop.max_iterations
"""
from __future__ import annotations
import os
import sys
import argparse
from pathlib import Path

# 独立项目: qa_loop.py + fallback_chain.py 与本文件同目录, 无需依赖 skillforge
_HERE = str(Path(__file__).resolve().parent)
if _HERE not in sys.path:
    sys.path.insert(0, _HERE)

from qa_loop import QALoop  # noqa: E402


def make_llm_call_fn():
    """构建真实 LLM 调用函数 (注入到 QALoop.call_fn)

    按 provider 用对应 SDK, 支持 base_url 中转代理。
    call_fn(model, prompt, system_prompt=None, **kw) -> text
    需要: 对应 SDK 已装 + api_key 已设 (从 yaml/${VAR} 或明文)
    """
    def call_fn(model, prompt, system_prompt=None, **kw):
        provider = getattr(model, "provider", "anthropic")
        # anthropic 协议 (中转无 /v1 时也走此)
        if provider == "anthropic":
            try:
                import anthropic
            except ImportError as e:
                raise RuntimeError("pip install anthropic  (or switch provider)") from e
            client = anthropic.Anthropic(
                api_key=model.api_key, base_url=model.base_url)
            msg = client.messages.create(
                model=model.name, max_tokens=getattr(model, "max_tokens", 4096),
                system=system_prompt or "",
                messages=[{"role": "user", "content": prompt}])
            return msg.content[0].text
        # openai 协议 (中转带 /v1 / one-api / litellm)
        if provider in ("openai", "custom"):
            try:
                import openai
            except ImportError as e:
                raise RuntimeError("pip install openai  (or switch provider)") from e
            client = openai.OpenAI(api_key=model.api_key, base_url=model.base_url)
            messages = ([{"role": "system", "content": system_prompt}]
                        if system_prompt else []) + [{"role": "user", "content": prompt}]
            resp = client.chat.completions.create(model=model.name, messages=messages)
            return resp.choices[0].message.content
        raise NotImplementedError(f"provider '{provider}' 未支持; 请用 anthropic/openai/custom")
    return call_fn


def resolve_env_vars(value):
    """展开 ${VAR} 引用 (从环境变量读 api_key, 避免明文)"""
    if isinstance(value, str):
        if value.startswith("${") and value.endswith("}"):
            return os.environ.get(value[2:-1], "")
        return value
    if isinstance(value, dict):
        return {k: resolve_env_vars(v) for k, v in value.items()}
    if isinstance(value, list):
        return [resolve_env_vars(v) for v in value]
    return value


def main():
    parser = argparse.ArgumentParser(description="LoopEngine 研发闭环提效流水线")
    parser.add_argument("scope", nargs="?", default=".", help="变更范围 (文件/目录/diff)")
    parser.add_argument("--config", default=str(Path(__file__).parent / "config" / "qa-loop.yaml"))
    parser.add_argument("--checkpoint-dir", default=str(Path(__file__).parent / ".qa-checkpoints"))
    parser.add_argument("--max-iterations", type=int, default=None, help="覆盖 loop.max_iterations")
    parser.add_argument("--no-dry-run", action="store_true", help="真实运行 (调用模型)")
    parser.add_argument("--resume", action="store_true", help="从最近 checkpoint 续跑")
    args = parser.parse_args()

    qa = QALoop(config_path=args.config,
                checkpoint_dir=args.checkpoint_dir,
                agent_md_dir=str(Path(__file__).parent / "agents"),
                call_fn=make_llm_call_fn() if args.no_dry_run else None)

    # 覆盖 max_iterations
    if args.max_iterations is not None:
        qa.config.setdefault("loop", {})["max_iterations"] = args.max_iterations
        qa.max_iterations = args.max_iterations

    # 展开 agent_models 里的 ${VAR} (中转代理 key 等从环境读)
    if "agent_models" in qa.config:
        qa.config["agent_models"] = resolve_env_vars(qa.config["agent_models"])

    # 预构建各 agent 的 FallbackChain (真实运行才会真调; dry_run 仅占位)
    for agent_name in ("scope-analyzer", "code-reviewer", "bug-fixer",
                       "test-data-preparer", "test-runner", "confidence-evaluator"):
        chain = qa.build_chain(agent_name)
        if chain is not None and args.no_dry_run:
            print(f"[model] {agent_name} -> {chain.current_model.provider}/"
                  f"{chain.current_model.name}"
                  f"{' (relay: ' + chain.current_model.base_url + ')' if chain.current_model.base_url else ''}")

    result = qa.run(change_scope=args.scope,
                    dry_run=not args.no_dry_run,
                    resume=args.resume)

    # 退出码: 收敛=0, 升级=2 (人工介入), 未通过=1
    if result.converged:
        sys.exit(0)
    if result.escalated:
        sys.exit(2)
    sys.exit(1)


if __name__ == "__main__":
    main()
