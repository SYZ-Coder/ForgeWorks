"""run_group_b.py - 组B(简化): 闭环修复价值验证

挑5个种子 → bug-fixer(增强,含bug-hunting根因法) 修复 → LLM-judge 验证修复正确性
算: fix正确率 + 修根因率(非症状补丁)
控成本: 5种子 × (1 fix用Sonnet + 1 judge用Haiku) = 10次调用
"""
import sys, os, re, json
sys.path.insert(0, os.path.dirname(__file__))
from bug_seeds import SEEDS
from llm_call import make_call_fn

# 挑5个: 覆盖 安全/正确性/边界 + easy/medium/hard
SEEDS_B = ["B01", "B04", "B06", "B08", "B10"]

FIX_PROMPT = """你是bug修复专家。以下代码有一个已知bug: {desc}
请修复(修根因, 非症状补丁)。返回格式:
1. 修复后的完整函数(用 ```python 包裹)
2. 一行 ROOT_CAUSE: <你修的根因是什么, 用中文>

原代码:
```python
{code}
```"""

JUDGE_PROMPT = """你是修复评审专家。判断以下修复是否正确修了bug的根因。

已知bug: {desc}
期望命中关键词: {expected}

原代码:
```python
{code}
```

修复后代码:
```python
{fixed}
```

只返回JSON: {{"correct": true/false, "fixes_root": true/false, "reason": "中文简短理由"}}
- correct: 修复后bug是否消失(功能正确)
- fixes_root: 是否修根因(非仅加个判断/try掩盖症状)"""


def extract_code(text):
    m = re.search(r"```python\s*(.*?)\s*```", text, re.DOTALL)
    return m.group(1) if m else text.strip()


def extract_root(text):
    m = re.search(r"ROOT_CAUSE:\s*(.+)", text)
    return m.group(1).strip() if m else "(未说明)"


def extract_json_obj(text):
    t = re.sub(r"```json\s*|\s*```", "", text).strip()
    s, e = t.find("{"), t.rfind("}")
    if s != -1 and e > s:
        try:
            return json.loads(t[s:e + 1])
        except json.JSONDecodeError:
            pass
    return {}


def main():
    print("=" * 60)
    print("组B(简化): 闭环修复价值 (bug-fixer增强 + LLM-judge)")
    print("=" * 60)
    fix_call = make_call_fn("ANTHROPIC_DEFAULT_SONNET_MODEL", max_tokens=4096)
    judge_call = make_call_fn("ANTHROPIC_DEFAULT_HAIKU_MODEL", max_tokens=2048)
    print(f"fix模型: {fix_call.model_name}  judge模型: {judge_call.model_name}\n")

    seed_map = {s.id: s for s in SEEDS}
    results = []
    correct_n = root_n = 0

    for sid in SEEDS_B:
        s = seed_map[sid]
        # 1. 修复
        fix_text = fix_call(FIX_PROMPT.format(desc=s.description, code=s.code))
        fixed = extract_code(fix_text)
        root = extract_root(fix_text)
        # 2. judge
        jt = judge_call(JUDGE_PROMPT.format(desc=s.description, expected=s.expected_finding,
                                            code=s.code, fixed=fixed))
        j = extract_json_obj(jt)
        correct = bool(j.get("correct"))
        fixes_root = bool(j.get("fixes_root"))
        reason = j.get("reason", "(无)")
        correct_n += correct
        root_n += fixes_root
        results.append((sid, s.difficulty, correct, fixes_root, root, reason))
        c = "✓正确" if correct else "✗错误"
        r = "根因" if fixes_root else "症状"
        print(f"  {sid} ({s.difficulty}): {c} [{r}]  root: {root[:50]}")
        print(f"      judge: {reason[:80]}")

    # 汇总
    n = len(SEEDS_B)
    print("\n" + "=" * 60)
    print("组B结果汇总")
    print("=" * 60)
    print(f"{'指标':<20} {'值':>10}")
    print("-" * 35)
    print(f"{'修复正确率':.<20} {correct_n}/{n} ({correct_n/n*100:.0f}%)")
    print(f"{'修根因率(非症状)':.<20} {root_n}/{n} ({root_n/n*100:.0f}%)")
    print("\n按难度:")
    for d in ("easy", "medium", "hard"):
        items = [r for r in results if r[1] == d]
        if items:
            c = sum(r[2] for r in items)
            print(f"  {d:<8} 正确 {c}/{len(items)}")

    return {"correct_rate": correct_n / n, "root_rate": root_n / n}


if __name__ == "__main__":
    main()
