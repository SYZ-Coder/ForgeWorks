"""llm_call.py - LLM 调用层 (urllib 直调中转, 无 SDK 依赖)

环境: ANTHROPIC_BASE_URL + ANTHROPIC_AUTH_TOKEN (Anthropic格式中转)
auth: x-api-key
模型: ANTHROPIC_DEFAULT_SONNET_MODEL (deepseek-v4) / ...HAIKU... (qwen3.7)
"""
import os, json, urllib.request, urllib.error


def make_call_fn(model_env: str = "ANTHROPIC_DEFAULT_SONNET_MODEL", max_tokens: int = 4096):
    """返回 call(prompt, system_prompt=None) -> text

    注: deepseek-v4 等是 reasoning 模型, content 第一个block是thinking.
    解析时跳过thinking, 只取 type=='text' 的block.
    max_tokens 要够大 (thinking+answer), 默认4096.
    """
    base = os.environ["ANTHROPIC_BASE_URL"].rstrip("/")
    token = os.environ["ANTHROPIC_AUTH_TOKEN"]
    model = os.environ[model_env]
    headers = {"x-api-key": token, "anthropic-version": "2023-06-01",
               "content-type": "application/json"}

    def call(prompt: str, system_prompt: str = None) -> str:
        body = {"model": model, "max_tokens": max_tokens,
                "messages": [{"role": "user", "content": prompt}]}
        if system_prompt:
            body["system"] = system_prompt
        req = urllib.request.Request(
            base + "/v1/messages", data=json.dumps(body).encode(),
            headers=headers, method="POST")
        try:
            with urllib.request.urlopen(req, timeout=120) as r:
                resp = json.loads(r.read().decode())
            content = resp.get("content", [])
            # 跳过thinking block, 只取text block (reasoning模型兼容)
            texts = [b.get("text", "") for b in content if b.get("type") == "text"]
            return texts[0] if texts else ""
        except urllib.error.HTTPError as e:
            return f"[HTTP {e.code}] {e.read().decode()[:200]}"
        except Exception as e:
            return f"[ERR] {type(e).__name__}: {e}"

    call.model_name = model   # 暴露实际模型名
    return call


def extract_json_array(text: str) -> list:
    """从LLM文本提取JSON数组 (容错)"""
    import re
    t = re.sub(r"```json\s*|\s*```", "", text).strip()
    start = t.find("[")
    end = t.rfind("]")
    if start != -1 and end > start:
        try:
            return json.loads(t[start:end + 1])
        except json.JSONDecodeError:
            pass
    return []


def read_agent_body(agent_md: str) -> str:
    """读 agent .md 的 body (剥离frontmatter) 作为 system_prompt"""
    from pathlib import Path
    text = Path(agent_md).read_text(encoding="utf-8")
    if text.startswith("---"):
        parts = text.split("---", 2)
        return parts[2].strip() if len(parts) >= 3 else text
    return text
